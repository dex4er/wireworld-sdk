from wireworld.element import Input, Output, Shape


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

    def logic(self) -> None:
        self.Q = (self.Q or self.S) and not self.R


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

    def __init__(self) -> None:
        self.kept = False

    def logic(self) -> None:
        self.Q = self.kept
        if self.C:
            self.kept = self.D
