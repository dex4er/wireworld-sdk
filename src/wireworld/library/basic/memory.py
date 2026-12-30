from wireworld.element import DIRECTIONS, Element, Output, Period, Port, Variant
from wireworld.grid import CONDUCTOR, HEAD, TAIL, Grid, Point
from wireworld.wire import WIRE_PERIOD, around


class Memory:
    """A number that comes out on Q bit by bit, from the lowest one, over and over again.

    Memory(11, bits=5, period=6) gives 1, 1, 0, 1, 0, a bit every 6 generations, and then begins anew. With tap=20 the same
    bits come out on Tap as well, 20 generations later.

    It feeds a circuit that takes a number one bit after another, such as a serial adder. The first computers kept all
    their numbers like this, as pulses of sound that went around in long tubes of mercury. It is cheap, as the bits need
    nothing but the way they go. The price is that whoever needs a certain bit has to wait for it. The number cannot be
    changed here, so it is a memory only for reading.

    In WireWorld a wire is such a tube: a signal needs time to get from one end to the other, so a long wire holds all
    the bits that are on their way. When its end is connected to its start, they never get lost. An electron is a 1, and
    an empty place is a 0. The loop has as many cells as all the bits together take generations.

    It is folded to take less room, and a pair of rows, there and back, always holds the same number of bits. So the
    electrons stand in columns. When there is enough time between the bits, each of them has a pair of rows of its own,
    and the number can be read in a single column, with the lowest bit next to Q:

        +--->-------------+
        |  +-------<------+
        |  +------->------+
        |  +-------<------+
        |  +--->-----+
        +------<-----+----> Q

    A tap is a second wire that leaves the loop further on. It can be anywhere on the outer side: at the bottom, at the
    left or at the top. Real delay lines have taps too, to get the same signal at different times.
    """

    Q: Output
    Tap: Output

    def __init__(self, number: int, bits: int, period: int, tap: int | None = None) -> None:
        if period < WIRE_PERIOD:
            raise ValueError(f'the bits need at least {WIRE_PERIOD} generations each, not {period}')
        if bits < 1 or not 0 <= number < 1 << bits:
            raise ValueError(f'{number} does not fit into {bits} bits')
        self.bits = [bool(number >> bit & 1) for bit in range(bits)]
        # Tap shows a bit that was on Q so many periods ago.
        self.behind = (tap or 0) // period
        self.now = 0
        self.element = Element('Memory', [draw(self.bits, period, tap)])

    def logic(self) -> None:
        self.Q = self.bits[self.now % len(self.bits)]
        self.Tap = self.bits[(self.now - self.behind) % len(self.bits)]
        self.now += 1


def fold(length: int, rows: int) -> list[Point]:
    """The cells of a loop in the order of the electrons, from the top left corner, with a free row between the rows."""
    # With the turn at its end.
    row_length = length // rows
    way: list[Point] = [(-2, 0), (-1, 0)]
    for row in range(rows):
        # The last two are shorter, which makes up for the way back to the top.
        end = row_length - 1 if row < rows - 2 else row_length - 1 - rows
        cells = [(x, 2 * row) for x in range(end)]
        if row % 2 == 0:
            way += [*cells, (end, 2 * row + 1)]
        elif row < rows - 1:
            way += [*reversed(cells), (-1, 2 * row + 1)]
        else:
            way += [*reversed(cells), (-1, 2 * row), (-2, 2 * row)]
    return way + [(-3, y) for y in range(2 * rows - 3, 0, -1)]


def draw(bits: list[bool], period: int, tap: int | None) -> Variant:
    """The cells of the loop with the electrons of the number and the exits."""
    length = len(bits) * period
    # As many rows as possible, with the same number of bits in each pair of them.
    foldings = (2 * pairs for pairs in range(len(bits), 0, -1) if len(bits) % pairs == 0)
    rows = next((rows for rows in foldings if length % rows == 0 and length // rows > rows + 1), None)
    if rows is None:
        raise ValueError(f'the loop has to have an even number of cells, at least 8, not {length}')
    way = fold(length, rows)
    bottom = 2 * rows - 2

    def inside(point: Point) -> Point:
        # There is one row of empty cells around the loop.
        return (point[0] + 4, point[1] + 1)

    # The last turn at the right. A signal is on Q when the electron itself is already one cell further.
    turn = (length // rows - 1 - rows, bottom - 1)
    start = way.index(turn) + 1
    exits = [('Q', turn, 'E', way[start])]
    delay = {'Q': 0}
    if tap is not None:
        # From Q to the end of the first row.
        last = length - start + way.index((length // rows - 2 if rows > 2 else turn[0] - 1, 0))
        if not 0 < tap <= last:
            raise ValueError(f'a tap can be from 1 to {last} generations after Q, not {tap}')
        step = (start + tap) % length
        same, before = way[step], way[step - 1]
        side = 'S' if same[1] == bottom else 'N' if same[1] == 0 else 'W'
        # Right behind a turn it leaves from the turn itself, as Q does. It would light up too late otherwise.
        straight = 0 in (same[0] - before[0], same[1] - before[1])
        exits.append(('Tap', same if straight else before, side, same))
        delay['Tap'] = tap % period

    cells = Grid(dict.fromkeys(way, CONDUCTOR))
    for number, bit in enumerate(bits):
        if bit:
            head = start - number * period
            cells[way[head]] = HEAD
            cells[way[head - 1]] = TAIL

    ports: dict[str, Port] = {}
    # What belongs to the wires that will be connected.
    free: set[Point] = set()
    for name, cell, side, same in exits:
        dx, dy = DIRECTIONS[side]
        port = (cell[0] + dx, cell[1] + dy)
        wire = (port[0] + dx, port[1] + dy)
        # An electron that is at the exit just now is in both wires.
        cells[port] = cells[same]
        ports[name] = Port(name, inside(port), (dx, dy))
        free |= {wire, *around(wire)}
    empty = {point for cell in cells for point in around(cell)} - cells.keys() - free

    return Variant(
        width=length // rows + 5,
        height=2 * rows + 1,
        cells=cells.map(inside),
        reserved=frozenset(map(inside, empty)),
        inputs={},
        outputs=ports,
        delay=delay,
        period=Period(period, period),
        clocked=True,
    )
