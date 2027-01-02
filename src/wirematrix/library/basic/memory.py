from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

from wirematrix.element import DIRECTIONS, Element, Input, Output, Period, Port, Variant
from wirematrix.grid import CONDUCTOR, HEAD, TAIL, Grid, Point
from wirematrix.hardware import Hardware, binary, flip_flops
from wirematrix.wire import WIRE_PERIOD, around


class Memory:
    """A number that comes out on Q bit by bit, from the lowest one, over and over again.

    Memory(11, bits=5, period=6) gives 1, 1, 0, 1, 0, a bit every 6 generations, and then begins anew. With tap=20 the same
    bits come out on Tap as well, 20 generations later. With write=True the number is only what it has at the start: a
    signal on W makes it take the bit that is on D, in the place of the one that is on Q at this moment.

    It feeds a circuit that takes a number one bit after another, such as a serial adder, and can keep its result. The
    first computers kept all their numbers like this, as pulses of sound that went around in long tubes of mercury. It is
    cheap, as the bits need nothing but the way they go. The price is that whoever needs a certain bit has to wait for it.

        W  D    the bit that passes
        0  -    goes on as it was
        1  0    is 0 from now on
        1  1    is 1 from now on

    W has to be there for each bit that changes. When it is there for a whole round and D is silent, all the bits are 0.
    What comes a period later is written one place higher, as the loop has moved on in the meantime. To know where a number
    begins, take a Clock with a tick for each round, and with the period of the bits as its pace.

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

    A tap is a second wire that leaves the loop further on, on its outer side or at one of the turns at the right. Real
    delay lines have taps too, to get the same signal at different times.

    The one that can be written is a FlipFlopD with a longer loop. A flip-flop has room for a single electron, so it keeps
    one bit. Here its loop is cut open, and the long one is put in between. The gates stay as they are: each bit has to pass
    them once in a round, and there it can be stopped, and a new one can start in its place.
    """

    # Each period has a bit of its own, so what comes back late is for another one.
    moving = True

    D: Input
    W: Input
    Q: Output
    Tap: Output

    def __init__(self, number: int, bits: int, period: int, tap: int | None = None, write: bool = False) -> None:
        if period < WIRE_PERIOD:
            raise ValueError(f'the bits need at least {WIRE_PERIOD} generations each, not {period}')
        if bits < 1 or not 0 <= number < 1 << bits:
            raise ValueError(f'{number} does not fit into {bits} bits')
        loop = writable(bits, period) if write else readable(bits, period)
        self.number = number
        self.bits = bits
        self.write = write
        self.capacity = bits if write else 0
        self.constant = 0 if write else bits
        # How many generations a bit needs to come back to the same place.
        self.round = bits * period
        # Q shows the bit from before the write, so it can come back to D through gates.
        self.registered = write
        variant = draw(loop, number, bits, period, tap)
        # Tap shows a bit that was on Q so many periods ago.
        self.behind = 0 if tap is None else (loop.delay + tap) // period
        # One with inputs works before the generation 0 too, for what is on its way out then.
        self.now = -max(variant.delay.values()) // period if write else 0
        self.element = Element('Memory', [variant])

    @property
    def verilog(self) -> Hardware:
        """A ring of bits, as the loop: the lowest one is the one that comes to the output now."""
        start = [bool(self.number >> (self.now + place) % self.bits & 1) for place in range(self.bits)]
        behind = -self.behind % self.bits
        outputs = self.element.variants[0].outputs
        lines = 'reg [BITS-1:0] kept;\n'
        lines += 'assign Q = kept[0];\n'
        lines += f'assign Tap = kept[{behind}];\n' if 'Tap' in outputs else ''
        back = '(W ? D : kept[0])' if self.write else 'kept[0]'
        return Hardware(
            [lines, flip_flops('kept', f'{{{back}, kept}} >> 1')], {'BITS': self.bits, 'START': binary(start)}
        )

    def logic(self) -> None:
        place = self.now % self.bits
        self.Q = bool(self.number >> place & 1)
        self.Tap = bool(self.number >> (self.now - self.behind) % self.bits & 1)
        if self.write and self.W:
            self.number = self.number & ~(1 << place) | self.D << place
        self.now += 1


@dataclass
class Loop:
    """The way of the bits, and all that is around it."""

    # In the order of the electrons.
    way: list[Point]
    # Where the lowest bit is in the generation 0.
    origin: int
    # Q leaves so many cells further on, to this side.
    delay: int
    side: str
    # The taps that are possible, as generations after Q, with their sides.
    taps: dict[int, str]
    # The cells that are not a part of the loop, with their inputs.
    gates: Grid = field(default_factory=Grid)
    inputs: Mapping[str, Point] = field(default_factory=dict[str, Point])
    # The cells that light up together with one of the loop, given by its index, when an electron passes there.
    beside: Mapping[int, Iterable[Point]] = field(default_factory=dict[int, tuple[Point, ...]])


def draw(loop: Loop, number: int, bits: int, period: int, tap: int | None) -> Variant:
    """The cells with the electrons of the number, and with the exits."""
    way = loop.way
    cells = Grid(loop.gates)
    cells.update(dict.fromkeys(way, CONDUCTOR))
    for bit in range(bits):
        if number >> bit & 1:
            head = (loop.origin - bit * period) % len(way)
            for index, state in ((head, HEAD), (head - 1, TAIL)):
                cells.update(dict.fromkeys([way[index], *loop.beside.get(index % len(way), ())], state))

    exits = {'Q': (loop.delay, loop.side)}
    if tap is not None:
        if tap not in loop.taps:
            if not loop.taps:
                raise ValueError('there is no place for a tap in such a short loop')
            first = [steps for steps in loop.taps if steps - 1 not in loop.taps]
            last = [steps for steps in loop.taps if steps + 1 not in loop.taps]
            spans = (
                f'{least} to {most}' if least < most else f'{least}' for least, most in zip(first, last, strict=True)
            )
            raise ValueError(f'a tap can be {" or ".join(spans)} generations after Q, not {tap}')
        exits['Tap'] = (loop.delay + tap, loop.taps[tap])
    ports = {name: (point, DIRECTIONS['W']) for name, point in loop.inputs.items()}
    for name, (steps, side) in exits.items():
        index = (loop.origin + steps) % len(way)
        same, before = way[index], way[index - 1]
        # Right behind a turn it leaves from the turn itself. It would light up too late otherwise.
        straight = 0 in (same[0] - before[0], same[1] - before[1])
        x, y = same if straight else before
        dx, dy = DIRECTIONS[side]
        # An electron that is at the exit just now is in both wires.
        cells[x + dx, y + dy] = cells[same]
        ports[name] = ((x + dx, y + dy), (dx, dy))

    # What belongs to the wires that will be connected.
    wires = [(x + dx, y + dy) for (x, y), (dx, dy) in ports.values()]
    free = {*wires, *(point for wire in wires for point in around(wire))}
    empty = {point for cell in cells for point in around(cell)} - cells.keys() - free
    # There is one row of empty cells around all, with the ports in it.
    left, top, right, bottom = Grid(dict.fromkeys(cells.keys() - {at for at, _ in ports.values()}, CONDUCTOR)).bounds()

    def move(point: Point) -> Point:
        return (point[0] - left + 1, point[1] - top + 1)

    placed = {name: Port(name, move(at), facing) for name, (at, facing) in ports.items()}
    return Variant(
        width=right - left + 3,
        height=bottom - top + 3,
        cells=cells.map(move),
        reserved=frozenset(map(move, empty)),
        inputs={name: placed[name] for name in loop.inputs},
        outputs={name: placed[name] for name in exits},
        delay={name: steps % period if name == 'Tap' else steps for name, (steps, _) in exits.items()},
        period=Period(period, period),
        clocked=True,
    )


def foldings(bits: int, length: int) -> Iterable[tuple[int, int]]:
    """The numbers of rows with the length of a row, the highest first, with the same number of bits in each pair of rows."""
    for pairs in range(bits, 0, -1):
        if bits % pairs == 0:
            # The turn at the end takes one cell more.
            yield 2 * pairs, -(-length // (2 * pairs)) - 1


def fold(rows: int, width: int, shorter: int) -> list[Point]:
    """The rows of a loop in the order of the electrons, with a free one after each. The last two are shorter.

    They start at the top, at x = 0, and end at the bottom in the same column.
    """
    way: list[Point] = []
    for row in range(rows):
        end = width if row < rows - 2 else width - shorter
        cells = [(x, 2 * row) for x in range(end)]
        if row % 2 == 0:
            way += [*cells, (end, 2 * row + 1)]
        else:
            way += reversed(cells)
            if row < rows - 1:
                way.append((-1, 2 * row + 1))
    return way


def turns(way: list[Point]) -> set[int]:
    """The indexes of the cells right behind the turns at the right side, where a wire can leave as well."""
    return {i for i in range(len(way)) if way[i - 2][0] < way[i - 1][0] > way[i][0]}


# Only for reading.


def readable(bits: int, period: int) -> Loop:
    """A folded loop with the way back to the top at its left side."""
    length = bits * period
    for rows, width in foldings(bits, length):
        # What the two last rows are shorter makes up for the way back.
        shorter = rows
        if length % rows == 0 and width > shorter:
            break
    else:
        raise ValueError(f'the loop has to have an even number of cells, at least 8, not {length}')
    bottom = 2 * rows - 2
    back = [(-1, bottom), (-2, bottom), *((-3, y) for y in range(bottom - 1, 0, -1)), (-2, 0), (-1, 0)]
    way = fold(rows, width, shorter) + back

    # Q leaves from the last turn at the right. A signal is there when the electron itself is one cell further.
    origin = way.index((width - shorter, bottom - 1)) + 1
    # From there to the end of the first row, all around.
    last = length - origin + way.index((width - 1 - (shorter if rows == 2 else 0), 0))
    around_it = {tap: way[(origin + tap) % length] for tap in range(1, last + 1)}
    taps = {tap: 'S' if y == bottom else 'N' if y == 0 else 'W' for tap, (_, y) in around_it.items()}
    taps |= dict.fromkeys(sorted((index - origin) % length for index in turns(way) - {origin}), 'E')
    return Loop(way, origin, 0, 'E', taps)


# With the gates of a FlipFlopD.


@dataclass
class Gates:
    """The gates of a FlipFlopD, with its loop cut open. The cells of the turn that is left of it are marked with "o"."""

    diagram: str
    # When an electron that starts together with the signals on D and W is in the last cell of the turn.
    time: int
    # The column that is free of the gates from the top to the bottom.
    right: int
    # What the electron lights beside the loop, one generation after it is in the first and in the last cell of the turn.
    first: tuple[Point, ...]
    last: tuple[Point, ...] = ()


# The bits come from the right at the bottom, go up through the turn and leave to the right again. In the diagrams D goes to
# the gate "W and not D" at the top. From there comes the signal that stops a bit: it lights the bar of three cells above the
# upper end of the turn, and the bit cannot pass. W goes also down, and lights the upright bar at the lower end. One of its
# cells belongs to the loop, and there a new bit starts, always. When D is silent, it is stopped at once.
GATES = {
    # Two loops of 4 cells keep the gate of D and the bar above the turn ready for signals that follow so fast, as in
    # FlipFlopD.
    4: Gates(
        """
        ..............
        ....#..@......
        D####@*.#.....
        ....#..#......
        ...###........
        ....#...*..#..
        ...#.###*##.*.
        ..#.....*..@..
        ..#....@@@....
        ..#.....o.....
        W#.....o......
        ..#....o......
        ..#...##o.....
        ..#..#.#......
        ..#.#.........
        ...#..........
        """,
        time=12,
        right=14,
        first=((7, 12), (7, 13)),
    ),
    # Nothing moves here without a signal, so it is for all the longer periods.
    5: Gates(
        """
        .........
        D###.....
        ....#....
        ...###...
        ....#....
        ...#.#...
        ..#...#..
        ..#..###.
        ..#...o..
        W#...o...
        ..#..o...
        .#..##o..
        .#.#.#...
        ..#......
        """,
        time=10,
        right=9,
        first=((5, 11), (5, 12)),
        last=((5, 7), (6, 7), (7, 7)),
    ),
}


def writable(bits: int, period: int) -> Loop:
    """The gates at the left, and the loop at the right, folded when there is enough of it."""
    length = bits * period
    if period < min(GATES) or length < 8:
        raise ValueError(
            f'to be written, the bits need at least {min(GATES)} generations each, and at least 8 together, '
            f'not {period} and {length}'
        )
    gates = GATES[max(least for least in GATES if least <= period)]
    cells = Grid()
    turn: list[Point] = []
    inputs: dict[str, Point] = {}
    for y, line in enumerate(gates.diagram.split()):
        for x, char in enumerate(line):
            if char == 'o':
                turn.insert(0, (x, y))
            elif char != '.':
                cells[x, y] = {'@': HEAD, '*': TAIL}.get(char, CONDUCTOR)
                if char not in '@*#':
                    inputs[char] = (x, y)

    for rows, width in foldings(bits, length):
        way = close(turn, gates.right, length, rows, width)
        if way:
            break
    else:
        raise ValueError(f'there is no way to fold a loop of {length} cells')

    last = len(turn) - 1
    origin = (last - gates.time) % length
    _, top, right, bottom = Grid(dict.fromkeys(way[last + 1 :], CONDUCTOR)).bounds()

    behind_turns = turns(way)

    def side(steps: int) -> str | None:
        """Where a wire can leave the loop, so many generations after the origin."""
        index = (origin + steps) % length
        x, y = way[index]
        if index <= last:
            return None
        if y == bottom:
            return 'S'
        if y == top and x >= gates.right:
            return 'N'
        return 'E' if index in behind_turns or (x == right and rows == 2) else None

    sides = {steps: found for steps in range(gates.time + length) if (found := side(steps))}
    # Before the gates, but after they have done with the bit in the round before.
    delay = min(steps for steps in sides if steps > gates.time - length)
    # A tap is behind the gates, so it shows what is written. This must not be in the same period, as it would depend on D.
    ready = max(period, gates.time + 1)
    taps = {tap: sides[delay + tap] for tap in range(2, length - 1) if delay + tap >= ready and delay + tap in sides}
    beside = {1: gates.first, last + 1: gates.last}
    return Loop(way, origin, delay, sides[delay], taps, cells, inputs, beside)


def close(turn: list[Point], right: int, length: int, rows: int, width: int) -> list[Point] | None:
    """A loop of so many cells through the turn at the gates, or None if it cannot be folded in this way."""
    (_, low), (start, high) = turn[0], turn[-1]
    # It leaves in the row below the last cell, to the right.
    start, out = start + 1, high + 1
    # One of both rows gives an even rest, whose halves can be put into two rows.
    for bottom in (low, low + 1):
        if rows == 2:
            sides = range(out + 1, bottom)
            width, odd = divmod(length - len(turn) - len(sides), 2)
            if odd or width < 1:
                continue
            there = [(start + x, out) for x in range(width)]
            back = [(x, bottom) for x, _ in reversed(there)]
            return [*turn, *there, *((start + width, y) for y in sides), *back]
        top = bottom - 2 * rows + 2
        up = [
            *((x, out) for x in range(start, right)),
            *((right, y) for y in range(out - 1, top, -1)),
            (right + 1, top),
            (right + 2, top),
        ]
        back = [(x, bottom) for x in range(right + 2, start - 1, -1)]
        whole = len(turn) + len(up) + len(fold(rows, width, 0)) + len(back)
        shorter, odd = divmod(whole - length, 2)
        if odd or not 0 <= shorter < width:
            continue
        return [*turn, *up, *((x + right + 3, y + top) for x, y in fold(rows, width, shorter)), *back]
    return None
