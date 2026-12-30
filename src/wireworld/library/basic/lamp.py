from itertools import pairwise
from textwrap import dedent

from wireworld.element import Input, Output, Shape
from wireworld.grid import Point
from wireworld.wire import around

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


class Lamp:
    """A wire with a ring beside it, which shows whether a signal has gone through.

    A signal is gone in a moment, and it is hard to see what a circuit has answered. So the first signal puts an
    electron into the ring, and it goes around there for ever. It is the simplest memory: an Or with its output
    brought back to one of its inputs. Nothing puts it out, not even the next signals: for that there is a flip-flop.

    The ring is only for the eyes, so logic() knows nothing of it.

    Lamp(3) has 3 rings, to be seen from far away: the small one, and larger ones below it. Each one is lit by the
    ring before it, again and again, so the large ones fill up with electrons.
    """

    A: Input
    Y: Output

    shapes = [Shape(SMALL, delay=8, period='3+')]

    def __init__(self, rings: int = 1) -> None:
        if rings < 1:
            raise ValueError(f'a lamp has at least 1 ring, not {rings}')
        if rings > 1:
            self.shapes = [large(rings)]

    def logic(self) -> None:
        self.Y = self.A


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
    return Shape(diagram(cells, 2 * middle), delay=2 * middle, period='3+')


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


def diagram(cells: set[Point], right: int) -> str:
    """The diagram of the cells, with the wire from A to Y in the row 1."""
    reserved = {p for cell in cells for p in around(cell)}
    marks = dict.fromkeys(reserved, '+') | dict.fromkeys(cells, '#') | {(0, 1): 'A', (right, 1): 'Y'}
    return '\n'.join(
        ''.join(marks.get((x, y), '.') for x in range(right + 1)) for y in range(max(y for _, y in reserved) + 1)
    )
