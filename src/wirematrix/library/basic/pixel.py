from wirematrix.element import DIRECTIONS, Element, Input, Light, Period, Port, Variant
from wirematrix.grid import CONDUCTOR, Grid, Point
from wirematrix.wire import WIRE_PERIOD, around


class Pixel:
    """A square that is lit as long as signals come to A. Pixel(6) has 6 rows of wire above the middle, and 6 below it.

    A picture on a screen is made of such points, each one either lit or dark, or of one of many colours. The more there are, the
    finer the picture, but each of them needs its own bit, and somebody has to bring it there.

    A cell of WireWorld is lit only for a moment, so a pixel is made of a wire on which many electrons run at the same time. It
    is folded in rows, with one free row between them, as electrons in wires that touch would get from one into the other. The
    wire parts at the entrance, and one half goes up and the other one down. So the light spreads from the middle, and it takes half of the
    time that a single wire would need.

    At the ends of the wire the electrons have nowhere to go and are gone. Nothing has to put the light out: when no more signals
    come, the last ones run through all the rows, and the pixel is dark.
    """

    A: Input

    shows = False

    def __init__(self, rows: int = 6) -> None:
        if rows < 1:
            raise ValueError(f'a pixel has at least 1 row in each half, not {rows}')
        # As wide as it is high, with the rows 2 cells apart.
        side = 4 * rows - 1
        middle = 2 * rows
        points: set[Point] = {(0, middle)}
        for half in (-1, 1):
            for row in range(rows):
                y = middle + half * (2 * row + 1)
                points |= {(x, y) for x in range(2, side)}
                # Each row begins and ends in one of these. A turn is a single cell between two rows, as an electron would cut a corner.
                start, end = (side, 1) if row % 2 else (1, side)
                points |= {(start, y)} if row == 0 else {(start, y - half)}
                points |= {(end, y)} if row == rows - 1 else set()

        cells = Grid(dict.fromkeys(points, CONDUCTOR))
        port, outside = (0, middle), (-1, middle)
        reserved = {point for cell in cells for point in around(cell)} - cells.keys() - {outside, *around(outside)}
        self.element = Element(
            'Pixel',
            [
                Variant(
                    width=side + 2,
                    height=4 * rows + 1,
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
