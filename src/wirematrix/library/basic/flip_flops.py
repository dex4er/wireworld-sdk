from dataclasses import replace
from functools import cache

from wirematrix.element import Element, Input, Output, Shape, Variant, define
from wirematrix.grid import HEAD, Grid
from wirematrix.hardware import Hardware, binary, flip_flops

# How many periods a flip-flop has to get into its new state.
SETTLED = 20


@cache
def turned_on(kind: type, *ports: str) -> Element:
    """The shapes of a flip-flop after signals on these inputs, when everything has come to rest in them.

    What it remembers is only an electron more in its cells, or in a few loops, so there is no second diagram to draw.
    """
    variants = define(kind, getattr(kind, 'shapes', [])).variants
    started: list[Variant] = []
    for shape in variants:
        assert shape.period
        cells = Grid(shape.cells)
        for name in ports:
            cells[shape.inputs[name].at] = HEAD
        # The signal is through long before, and a whole number of periods keeps the loops in step.
        started.append(replace(shape, cells=cells.run(SETTLED * shape.period.least)))
    return Element(kind.__name__, started)


class FlipFlopRS:
    """A memory of one bit. Q stays on after a signal on S, until one comes on R.

    A gate forgets, a flip-flop remembers: S (set) turns it on, R (reset) turns it off, and without them it stays as
    it was. When both come together, R wins. It notes that something has happened until someone deals with it, and
    with a few gates before it, it becomes a cell of a register.

    What it remembers is an electron in a loop, and in each round a signal leaves on Q. So it has a rhythm, as long as
    the loop, and S and R have to keep it.

    S comes in through a bar of three cells, one of which is in the loop. The cell of the loop behind it sees three
    heads and stays dark, so the electron starts in one direction only. R lights another bar in the moment when the
    electron passes its middle, and the electron is gone. Q leaves the loop just behind that bar, or there would be
    one signal more after each reset. The wire of S is bent, so that both signals meet the electron at the same time.
    """

    S: Input
    R: Input
    Q: Output

    capacity = 1

    shapes = [
        # A loop of 4 cells. In such a short round the bar of R would not be ready again: the electron that passes
        # lights it too, and too late for the next signal. So a second loop, at the right of the wire of R, lights it
        # in each round a moment earlier.
        Shape(
            """
            ...++++++.
            ++++#++@++
            R####@*+#+
            ++++#++#++
            ..+###+++.
            ..++#+++++
            .++#+####Q
            ++###+++++
            +#+#++....
            +#+++.....
            +#+.......
            S++.......
            ++........
            """,
            delay=11,
            period=4,
        ),
        # A loop of 6 cells. The bar has time enough, so there is no second loop, and it is empty when it is off.
        Shape(
            """
            +++++..
            R###++.
            ++++#++
            ..+###+
            ..++#++
            ..+#+#Q
            .++#+#+
            ++###++
            +#+#++.
            +#+++..
            S++....
            ++.....
            """,
            delay=8,
            period=6,
        ),
    ]

    def __init__(self, on: bool = False) -> None:
        self.on = on
        if on:
            self.element = turned_on(FlipFlopRS, 'S')

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg kept;
            assign Q = (kept | S) & ~R;
        """
        return Hardware([lines, flip_flops('kept', 'Q')], {'START': binary([self.on])})

    def logic(self) -> None:
        self.on = (self.on or self.S) and not self.R
        self.Q = self.on


class FlipFlopD:
    """A memory of one bit that follows a clock. A signal on C makes it take the bit that is on D.

    FlipFlopRS changes whenever something comes. In a larger circuit that is a problem, as results come at different
    times, and half of them may be old when the other half is new already. This one looks at D only when the clock says
    so, and keeps the bit until the next time. So the whole circuit goes on step by step. A row of them with a common
    clock is a register, which keeps a number.

    Q shows what has been kept until now, and the new bit from the next period on. This is what lets one feed another:
    with the same signal on C, the second one takes the old bit of the first one, while the first one takes a new bit.
    So bits move by one place with each signal of the clock, and that is a shift register. If the new bit were on Q
    at once, it would run through all of them.

    It is a FlipFlopRS with one gate before it. The clock always sets it, and also resets it, unless D stops that. As
    the reset wins, what stays is D:

        C  D    S  R    kept
        0  -    0  0    as it was
        1  1    1  0    1
        1  0    1  1    0

    The gate is an AND-NOT, "C and not D", so there is no need for a Not, nor for wires that cross. The usual way, to
    set it with "C and D", takes both. The signal of C parts in two, and its way to S has a detour below, as it has to
    come together with the one that goes through the gate to R.
    """

    D: Input
    C: Input
    Q: Output

    # Q does not depend on the signals of the same period, so it can come back to the inputs through gates.
    registered = True

    capacity = 1

    shapes = [
        # Two gates with a loop of 4 cells beside each: the upper left one is for D, and the other for R of the
        # flip-flop. The loops keep both gates ready for signals that follow so fast, as in FlipFlopRS.
        Shape(
            """
            ...++++++.....
            ++++#++@++....
            D####@*+#+....
            ++++#++#++....
            ..+###+++++++.
            ..++#+++*++#++
            .++#+###*##+*+
            .+#+++++*++@++
            .+#+..+@@@+++.
            ++#+..++#+++++
            C#++.++#+####Q
            ++#+++###+++++
            .+#++#+#++....
            .+#+#++++.....
            .+#+#+........
            .++#++........
            ..+++.........
            """,
            delay=13,
            period=4,
        ),
        # The same for 6 generations, where no gate needs a loop.
        Shape(
            """
            +++++....
            D###++...
            ++++#++..
            ..+###+..
            ..++#++..
            .++#+#++.
            .+#+++#++
            .+#++###+
            ++#+++#++
            C#+++#+#Q
            ++#++#+#+
            +#++###++
            +#+#+#++.
            ++#++++..
            .+++.....
            """,
            delay=6,
            period=6,
        ),
    ]

    def __init__(self, on: bool = False) -> None:
        self.kept = on
        if on:
            self.element = turned_on(FlipFlopD, 'D', 'C')

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg kept;
            assign Q = kept;
        """
        return Hardware([lines, flip_flops('kept', 'C ? D : kept')], {'START': binary([self.kept])})

    def logic(self) -> None:
        self.Q = self.kept
        if self.C:
            self.kept = self.D


class FlipFlopT:
    """A memory of one bit that changes to the other state with each signal on T.

    T is for toggle, as a switch with a single button: the first press turns the light on, the next one off. With
    signals that come regularly, it is on every other time, so it works at half of their speed. That makes it the
    heart of counters and of clocks: one divides by 2, a row of eight by 256. A watch with a crystal of 32768
    vibrations in a second has fifteen of them to get a single tick.

    Q shows the state from before the signal on T, and the new one from the next period on, as in FlipFlopD. So "T and
    Q" means that it is just going from 1 to 0, and this is the carry to the next digit of a counter.

    It is an exclusive or with its output brought back to its input, and in WireWorld one cell is enough for that. A
    cell lights up when one or two of its neighbours are heads, but not with three. What it remembers is an electron
    in a loop, and T brings two heads next to a cell of this loop:

        off, no T    0 heads    it stays dark        off
        off, T       2 heads    it lights up         on
        on, no T     1 head     the electron passes  on
        on, T        3 heads    it stays dark        off
    """

    T: Input
    Q: Output

    # Q does not depend on the signals of the same period, so it can come back to the inputs through gates.
    registered = True

    capacity = 1

    shapes = [
        # The loop of 4 cells with the state is at the right, next to Q. The cell that decides is the one at its top,
        # with a column of three cells at its left: T lights the two upper ones, and the electron of the loop the
        # lowest one. The loop at the left has an electron all the time. While the state is off, it lights all
        # the three in each round, which starts nothing. While it is on, it stops what would run back to T.
        Shape(
            """
            ++++.....
            T##++....
            +++#+++..
            .+####++.
            .++@+##++
            ++*++#+#Q
            +#+@###++
            ++#++#++.
            .++++++..
            """,
            delay=4,
            period=4,
        ),
        # The loop of 6 cells with the state is at the right, next to Q. T goes around the hole at the left on both
        # sides. The lower way brings the two heads to the loop. The upper one comes to its top at the same time and
        # makes three heads there, so that the new electron goes in one direction only. In each round the loop sends
        # a signal back to the left. It lights all the three cells before T at once, and there it ends.
        Shape(
            """
            .++++..
            ++##++.
            +#+##++
            T#+#+#Q
            +###+#+
            ++#+#++
            .+++++.
            """,
            delay=0,
            period=6,
        ),
    ]

    def __init__(self, on: bool = False) -> None:
        self.on = on
        if on:
            self.element = turned_on(FlipFlopT, 'T')

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg kept;
            assign Q = kept;
        """
        return Hardware([lines, flip_flops('kept', 'kept ^ T')], {'START': binary([self.on])})

    def logic(self) -> None:
        self.Q = self.on
        if self.T:
            self.on = not self.on
