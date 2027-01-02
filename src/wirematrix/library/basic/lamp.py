from itertools import pairwise
from textwrap import dedent

from wirematrix.element import Input, Light, Output, Shape
from wirematrix.grid import Point
from wirematrix.hardware import Hardware, binary, flip_flops
from wirematrix.wire import around

# The two cells between the wire and the ring cannot be one: when an electron of the ring keeps a signal
# out, a cell next to both would take it from the wire one generation later and send it back.
SMALL = """
    +++++++++
    A#######Y
    +++#+++++
    .++#+++..
    .+####++.
    .++#++#+.
    .+#+++#+.
    .+#+++#+.
    .++###++.
    ..+++++..
"""


def shining(diagram: str, keeps: bool = False) -> Light:
    """All that is below the wire. The way into it is in the middle."""
    lines = dedent(diagram).strip('\n').split('\n')
    cells = {(x, y) for y, line in enumerate(lines) if y > 1 for x, char in enumerate(line) if char == '#'}
    return Light((len(lines[0]) // 2, 1), frozenset(cells), keeps)


def large(rings: int) -> Shape:
    """The small ring, and all the others around a common centre below it.

    Each ring gets a signal whenever an electron of the one before passes, so they fill up with electrons. That is why
    the small one is first: a ring next to the wire would have only one for each signal.
    """
    # From the outermost one. They get smaller by the room for the way into the next one. A ring as long as
    # twice the small one would take only two electrons, always at the same places, so 8 is not 9.
    sizes = [(9 + 6 * i, 8 + 7 * i) for i in reversed(range(rings - 1))]
    middle = sizes[0][0] // 2 + 1
    small = dedent(SMALL).strip('\n').split('\n')
    cells = {(x, 1) for x in range(2 * middle + 1)}
    cells |= {(x + middle - 4, y) for y, line in enumerate(small) if y > 1 for x, c in enumerate(line) if c == '#'}
    top = len(small) + 1
    bottom = top + sizes[0][1] - 1
    cells |= {(middle, top - 2), (middle, top - 1)}
    for number, (width, height) in enumerate(sizes):
        path = ring(middle, top, width, height)
        if number % 2:
            # The way into it is from below, as the top of the one around it is taken by its own way in.
            path = [(2 * middle - x, top + bottom - y) for x, y in path]
            inside = {(middle, top + 1), (middle, top + 2)}
            top, bottom = top + 3, bottom - 4
        else:
            inside = {(middle, bottom - 1), (middle, bottom - 2)}
            top, bottom = top + 4, bottom - 3
        cells |= {*path}
        if number < len(sizes) - 1:
            cells |= inside
    drawn = diagram(cells, 2 * middle)
    return Shape(drawn, delay=2 * middle, period='3+', light=shining(drawn, keeps=True))


def ring(middle: int, top: int, width: int, height: int) -> list[Point]:
    """A closed way clockwise, from the three cells in the middle of the top that let electrons in.

    It comes back to them from below, so its left side is two cells lower.
    """
    left, right, bottom = middle - width // 2, middle + width // 2, top + height - 1
    cut = (width - 3) // 3
    corners = [
        (middle - 1, top),
        (right - cut, top),
        (right, top + cut),
        (right, bottom - cut),
        (right - cut, bottom),
        (left + cut, bottom),
        (left, bottom - cut),
        (left, top + 2 + cut),
        (left + cut, top + 2),
        (middle - 1, top + 2),
        (middle, top + 1),
    ]
    path = corners[:1]
    for start, end in pairwise(corners):
        steps = max(abs(end[0] - start[0]), abs(end[1] - start[1]))
        dx, dy = (end[0] - start[0]) // max(steps, 1), (end[1] - start[1]) // max(steps, 1)
        path += [(start[0] + i * dx, start[1] + i * dy) for i in range(1, steps + 1)]
    return path


def fading(rings: int) -> Shape:
    """Rings around a common centre that are the same on the left and on the right.

    The two electrons of a signal come to the opposite side of a ring together, and there they are gone, or they join
    into one that goes on to the next ring inside.
    """
    outer = 3 * rings
    middle = outer + 1
    centre = outer + 4
    cells = {(x, 1) for x in range(2 * middle + 1)} | {(middle, 2)}
    # The side that the signal comes from: -1 is the top.
    side = -1
    for radius in range(outer, 0, -3):
        # One cell before the ring, in the place of the one between its halves, so that both get the signal at once.
        cells |= {(middle, centre + side * (radius + 1))}
        cut = radius // 3 + 1
        for x in range(1, radius + 1):
            y = min(radius, 2 * radius - cut - x)
            rows = range(radius - cut + 1) if x == radius else [y]
            cells |= {(middle + i * x, centre + j * y) for i in (-1, 1) for j in (-1, 1) for y in rows}
        # Where the halves meet, on the way to the next ring.
        cells |= {(middle, centre - side * (radius - 1))}
        side = -side
    drawn = diagram(cells, 2 * middle)
    return Shape(drawn, delay=2 * middle, period='3+', light=shining(drawn))


def diagram(cells: set[Point], right: int) -> str:
    """The diagram of the cells, with the wire from A to Y in the row 1."""
    reserved = {p for cell in cells for p in around(cell)}
    marks = dict.fromkeys(reserved, '+') | dict.fromkeys(cells, '#') | {(0, 1): 'A', (right, 1): 'Y'}
    return '\n'.join(
        ''.join(marks.get((x, y), '.') for x in range(right + 1)) for y in range(max(y for _, y in reserved) + 1)
    )


def counted(rings: int) -> int:
    if rings < 1:
        raise ValueError(f'a lamp has at least 1 ring, not {rings}')
    return rings


class Lamp:
    """A wire with a ring beside it, which is lit as long as signals come.

    A signal is gone in a moment, and it is hard to see what a circuit does. A lamp shows what is on the wire now, as the
    ones of a counter or of a machine that is on. When no more signals come, it goes out by itself, as a bulb without
    current. One that stays lit is an Alarm.

    The signal parts at the top of the ring and goes down both of its sides. At the bottom the two electrons meet, and as none
    can go where the other has just been, both are gone. So it is lit for 10 generations, half of the way around, and one that
    gets a signal every 6 generations never gets dark.

    Lamp(3) has 3 rings, to be seen from far away, each one inside of the one before. The two electrons that meet light the next
    ring, and the last ones meet in the middle of all. It takes longer then: 29 generations with 2 rings, and 58 with 3.

    The ring is only for the eyes, so nothing of it comes out on Y. To find out in a program whether the lamp is lit, there is `shows`.
    """

    A: Input
    Y: Output

    figure = 'circle'
    shows = False

    shapes = [fading(1)]

    def __init__(self, rings: int = 1) -> None:
        self.shapes = [fading(counted(rings))]

    verilog = """
        assign Y = A;
        assign light = A;
    """

    def logic(self) -> None:
        self.Y = self.A
        self.shows = self.A


class Alarm:
    """A wire with a ring beside it, which is lit by the first signal and stays lit.

    It tells that something has happened, even if only once and for a moment, as the light of a real alarm that stays on until
    somebody comes. In the same way it keeps the inputs and the result of a calculation, to be read when all the signals are
    long gone. One that goes out by itself is a Lamp.

    The first signal puts an electron into the ring, and it goes around there for ever. It is the simplest memory: an Or with
    its output brought back to one of its inputs. Nothing puts it out, not even the next signals: for that there is a
    flip-flop. So it shows a single result, and not a row of them.

    Alarm(3) has 3 rings, to be seen from far away: the small one, and larger ones below it. Each one is lit by the
    ring before it, again and again, so the large ones fill up with electrons.

    The ring is only for the eyes, so nothing of it comes out on Y. To find out in a program whether it is lit, there is `shows`.
    """

    A: Input
    Y: Output

    figure = 'dbl-circ'
    shows = False
    capacity = 1

    shapes = [Shape(SMALL, delay=8, period='3+', light=shining(SMALL, keeps=True))]

    def __init__(self, rings: int = 1) -> None:
        if counted(rings) > 1:
            self.shapes = [large(rings)]

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg kept;
            assign Y = A;
            assign light = kept | A;
        """
        return Hardware([lines, flip_flops('kept', 'light')], {'START': binary([self.shows])})

    def logic(self) -> None:
        self.Y = self.A
        self.shows = self.shows or self.A
