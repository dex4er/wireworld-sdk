"""A number that goes around in a loop of wire, for the serial adder.

A wire is a memory. A signal needs time to get from one end to the other, so a long wire holds all the bits that are on their
way, and when its end is connected to its start, they never get lost. The first computers kept their numbers like this, as
pulses of sound in long tubes of mercury. It is cheap, as the bits need nothing but the wire. The price is that they come
one after another, and whoever needs a certain one has to wait for it.
"""

from wireworld.element import DIRECTIONS, Element, Output, Period, Port, Variant
from wireworld.grid import CONDUCTOR, HEAD, TAIL, Grid, Point
from wireworld.wire import around


class Memory:
    """The bits of a number, one in each step of the clock, from the lowest one, over and over again.

    The loop is as long as all the steps together. It is folded, so that a bit moves by two rows in each step, one there and
    one back, with an empty row after each of them. This is why the electrons of all the bits stand in one column, and the number can be read from it: the lowest
    bit is next to the exit, and an empty place is a 0.

        +--->-------------+
        |  +-------<------+
        |  +------->------+
        |  +-------<------+
        |  +--->-----+
        +------<-----+----> Bit
    """

    Bit: Output
    # The same bit once more, on the other side of the loop and so many generations later. It is for a lamp.
    Show: Output

    def __init__(self, number: int, bits: int, step: int, show: int) -> None:
        if not 0 <= number < 1 << bits:
            raise ValueError(f'{number} does not fit into {bits} bits')
        if step % 2 or step // 2 <= 2 * bits + 1:
            raise ValueError(f'the time of a bit has to be an even number above {4 * bits + 2}, not {step}')
        self.bits = [bool(number >> bit & 1) for bit in range(bits)]
        self.now = 0
        self.element = Element('Memory', [draw(self.bits, step, show)])

    def logic(self) -> None:
        self.Bit = self.Show = self.bits[self.now % len(self.bits)]
        self.now += 1


def fold(bits: int, step: int) -> list[Point]:
    """The cells of the loop in the order of the electrons, from the top left corner."""
    rows = 2 * bits
    # A row and the turn at its end take half of a step.
    length = step // 2 - 1
    way: list[Point] = [(-2, 0), (-1, 0)]
    for row in range(rows):
        # The last two are shorter, which makes up for the way back to the top.
        end = length if row < rows - 2 else length - rows
        cells = [(x, 2 * row) for x in range(end)]
        if row % 2 == 0:
            way += [*cells, (end, 2 * row + 1)]
        elif row < rows - 1:
            way += [*reversed(cells), (-1, 2 * row + 1)]
        else:
            way += [*reversed(cells), (-1, 2 * row), (-2, 2 * row)]
    return way + [(-3, y) for y in range(2 * rows - 3, 0, -1)]


def draw(bits: list[bool], step: int, show: int) -> Variant:
    """The cells of the loop with the electrons of the number and both exits."""

    def inside(point: Point) -> Point:
        # There is one row of empty cells around the loop.
        return (point[0] + 4, point[1] + 1)

    way = fold(len(bits), step)
    # The last turn at the right. A signal is on the exit when the electron itself is already one cell further.
    turn = (step // 2 - 1 - 2 * len(bits), 4 * len(bits) - 3)
    start = way.index(turn) + 1
    above = way[(start + show) % len(way)]
    if above[1] != 0:
        raise ValueError(f'a signal is not in the first row {show} generations after it was on the exit')

    cells = Grid(dict.fromkeys(way, CONDUCTOR))
    for number, bit in enumerate(bits):
        if bit:
            head = start - number * step
            cells[way[head]] = HEAD
            cells[way[head - 1]] = TAIL

    ports: dict[str, Port] = {}
    # What belongs to the wires that will be connected.
    free: set[Point] = set()
    for name, cell, side, same in (('Bit', turn, 'E', way[start]), ('Show', above, 'N', above)):
        dx, dy = DIRECTIONS[side]
        port = (cell[0] + dx, cell[1] + dy)
        wire = (port[0] + dx, port[1] + dy)
        # An electron that is at the exit just now is in both wires.
        cells[port] = cells[same]
        ports[name] = Port(name, inside(port), (dx, dy))
        free |= {wire, *around(wire)}
    empty = {point for cell in cells for point in around(cell)} - cells.keys() - free

    return Variant(
        width=step // 2 + 5,
        height=4 * len(bits) + 1,
        cells=cells.map(inside),
        reserved=frozenset(map(inside, empty)),
        inputs={},
        outputs=ports,
        delay={'Bit': 0, 'Show': show},
        period=Period(step, step),
        clocked=True,
    )
