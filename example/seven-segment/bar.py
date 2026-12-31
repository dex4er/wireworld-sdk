"""A bar of a seven-segment display.

In a real display a bar is a light-emitting diode or a strip of a liquid crystal, which is lit as long as there is
current. Here it is a wire that parts into three, side by side, so that it can be seen from far away. The electrons run
into all three together, and at the end of the wires they are gone.

So there is no light that has to be put out: when no more electrons come, the last ones leave the bar in as many
generations as it is long, and it is dark.
"""

from wireworld.element import DIRECTIONS, Element, Input, Period, Port, Variant
from wireworld.grid import CONDUCTOR, Grid
from wireworld.wire import WIRE_PERIOD, around


class Bar:
    """Three wires of such a length. The electrons come in at the middle of the left side."""

    A: Input

    def __init__(self, length: int) -> None:
        # One row is left free above and below, as an electron nearby would get into the wires.
        port = (0, 3)
        fork = [port, (1, 2), (1, 4)]
        wires = [(x, y) for y in (1, 3, 5) for x in range(2, length)]
        cells = Grid(dict.fromkeys(fork + wires, CONDUCTOR))
        outside = (-1, 3)
        reserved = {point for cell in cells for point in around(cell)} - cells.keys() - {outside, *around(outside)}
        self.element = Element(
            'Bar',
            [
                Variant(
                    width=length + 1,
                    height=7,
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
