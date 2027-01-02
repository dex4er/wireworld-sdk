from wirematrix.element import DIRECTIONS, Element, Input, Light, Period, Port, Variant
from wirematrix.grid import CONDUCTOR, Grid, Point
from wirematrix.wire import WIRE_PERIOD, around


class Bar:
    """A bar that is lit as long as signals come to A, so that it can be seen from far away. Bar(40, wires=8) is 40 cells long.

    Displays are made of such bars, and in a real one each of them is a light-emitting diode or a strip of a liquid crystal,
    which is lit as long as there is current. Here it is a bundle of 2, 4, 8 or more wires side by side, with a tip at both
    ends. The more electrons run through it, the brighter it is.

    The wire that comes to the tip parts into two, and each of them again and again, until there are enough. All the
    ways are equally long, so the electrons run side by side. At the other end they meet and are gone. Nothing has to
    put the light out: when no more electrons come, the last ones leave the bar, and it is dark.
    """

    A: Input

    shows = False

    def __init__(self, length: int, wires: int) -> None:
        if wires < 2 or wires & (wires - 1):
            raise ValueError(f'each wire of a bar parts into two, so there are 2, 4, 8 or more, not {wires}')
        if length < 2 * wires:
            raise ValueError(f'a bar of {wires} wires is at least {2 * wires} cells long, not {length}')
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
                    lights={'': Light(port, frozenset(cells.keys() - {port}))},
                )
            ],
        )

    verilog = 'assign light = A;'

    def logic(self) -> None:
        self.shows = self.A
