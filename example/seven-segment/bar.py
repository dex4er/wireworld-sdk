"""The parts of the display: a bar, and what makes its light brighter.

In a real display a bar is a light-emitting diode or a strip of a liquid crystal, which is lit as long as there is
current. Here it is a bundle of wires side by side, so that it can be seen from far away, and it is lit as long as
electrons run through it. The more of them there are, the brighter it is.
"""

from wireworld.element import DIRECTIONS, Element, Input, Output, Period, Port, Shape, Variant
from wireworld.grid import CONDUCTOR, Grid, Point
from wireworld.wire import WIRE_PERIOD, around


class Doubler:
    """Makes two signals of each one, so that they follow each other every 3 generations and not every 6.

    A frequency doubler is an old trick of electronics: a signal is put together with its own copy that comes half a
    period later. A flip-flop here has a loop of 6 cells, so it cannot give more than a signal every 6 generations. A
    wire holds twice as many, as an electron needs only 3 cells: a head, a tail and one that rests.
    """

    A: Input
    Y: Output

    shapes = [
        # The signal parts at the bottom. One half goes straight up along the right side, and the other one around the left
        # side, which is 3 cells longer. They meet at the bar of 3 cells, as in an Or: the half that is first lights
        # the bar, and then too many cells are lit around the end of the other way for it to go back there.
        Shape(
            """
            ...##...
            ..#..#..
            ..#.###Y
            ..#..#..
            ..###...
            .#......
            A.......
            """,
            delay=7,
            period=3,
            facing={'A': 'S'},
        ),
    ]

    def __init__(self) -> None:
        self.before = False

    def logic(self) -> None:
        self.Y = self.A or self.before
        self.before = self.A


class Bar:
    """A bundle of wires with a tip at both ends, 2, 4, 8 or more of them. It is as long as it says, with the tips.

    The wire that comes to the tip parts into two, and each of them again and again, until there are enough. All the
    ways are equally long, so the electrons run side by side. At the other end they meet and are gone. Nothing has to
    put the light out: when no more electrons come, the last ones leave the bar, and it is dark.
    """

    A: Input

    def __init__(self, length: int, wires: int) -> None:
        # The tip is at the left, in the row 0. Each parting goes half as far to the sides as the one before it.
        tip: set[Point] = {(0, 0)}
        rows = [0]
        x = 0
        aside = wires // 2
        while aside:
            tip |= {(x + step, row + side * step) for row in rows for side in (-1, 1) for step in range(1, aside + 1)}
            rows = [row + side * aside for row in rows for side in (-1, 1)]
            x += aside
            aside //= 2
        straight = {(column, row) for row in rows for column in range(x, length - x)}
        points = tip | straight | {(length - 1 - column, row) for column, row in tip}

        # A row is left free above and below, as an electron nearby would get into the wires.
        cells = Grid(dict.fromkeys(((column, row + wires) for column, row in points), CONDUCTOR))
        port, outside = (0, wires), (-1, wires)
        reserved = {point for cell in cells for point in around(cell)} - cells.keys() - {outside, *around(outside)}
        self.element = Element(
            'Bar',
            [
                Variant(
                    width=length + 1,
                    height=2 * wires + 1,
                    cells=cells,
                    reserved=frozenset(reserved),
                    inputs={'A': Port('A', port, DIRECTIONS['W'])},
                    outputs={},
                    delay={},
                    period=Period(WIRE_PERIOD),
                )
            ],
        )

    def logic(self) -> None:
        """Nothing comes out of it."""
