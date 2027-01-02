"""A ring counter made of a loop of wire, for the scanner of KITT.

A ring counter has a row of outputs, and a single 1 that goes from each of them to the next one, and from the last one to
the first one again. In WireWorld this is just what an electron in a loop does. An output is a wire that leaves the loop:
when the electron passes it, a copy goes out, and the electron itself goes on.
"""

from typing import NamedTuple

from wirematrix.element import DIRECTIONS, Element, Period, Port, Variant
from wirematrix.grid import CONDUCTOR, HEAD, TAIL, Grid, Point
from wirematrix.hardware import Hardware, binary, flip_flops
from wirematrix.wire import around

# The distance between two electrons that follow each other.
RHYTHM = 6


class Exit(NamedTuple):
    """An output of the loop."""

    # The cell of the loop that it leaves, counted from the top left corner, and the side to which it goes: N, E, S or W.
    cell: Point
    side: str
    # How many generations after the start of a period a signal comes out here.
    delay: int = 0


class Loop:
    """A few electrons that go around clockwise, one after another, and come to one exit after another."""

    def __init__(self, width: int, height: int, electrons: int, exits: dict[str, Exit]) -> None:
        way = rectangle(width, height)
        steps = {name: way.index(exit.cell) for name, exit in exits.items()}
        if any(step % RHYTHM for step in (len(way), *steps.values())):
            raise ValueError(
                f'the loop and the ways to its exits have to be multiples of {RHYTHM}: {len(way)}, {steps}'
            )

        self.electrons = electrons
        self.exits = exits
        # All the time is counted in periods: of a whole round, of the way to each exit, and since the start.
        self.round = len(way) // RHYTHM
        self.places = {name: step // RHYTHM for name, step in steps.items()}
        self.now = 0
        self.element = Element('Loop', [draw(way, width, height, electrons, exits)])

    @property
    def verilog(self) -> Hardware:
        """On a chip it is the ring counter of the textbooks: flip-flops in a circle, which pass the signals on."""
        start = [(self.now + place) % self.round < self.electrons for place in range(self.round)]
        outputs = [
            f'assign {name} = kept[{(self.exits[name].delay // RHYTHM - place) % self.round}];'
            for name, place in self.places.items()
        ]
        lines = ['reg [BITS-1:0] kept;', *outputs, flip_flops('kept', '{kept[0], kept} >> 1')]
        return Hardware(lines, {'BITS': self.round, 'START': binary(start)})

    def logic(self) -> None:
        for name, place in self.places.items():
            time = self.now + self.exits[name].delay // RHYTHM
            # The first electron is there at its place, and the others come right after it.
            setattr(self, name, (time - place) % self.round < self.electrons)
        self.now += 1


def rectangle(width: int, height: int) -> list[Point]:
    """The cells of the loop in the order of the electrons. The corners are left out, as a signal goes across there."""
    right, bottom = width - 1, height - 1
    return [
        *((x, 0) for x in range(1, right)),
        *((right, y) for y in range(1, bottom)),
        *((x, bottom) for x in range(right - 1, 0, -1)),
        *((0, y) for y in range(bottom - 1, 0, -1)),
    ]


def draw(way: list[Point], width: int, height: int, electrons: int, exits: dict[str, Exit]) -> Variant:
    """The cells of the loop with its electrons and exits."""

    def inside(point: Point) -> Point:
        # There is one row of empty cells around the loop.
        return (point[0] + 1, point[1] + 1)

    cells = Grid(dict.fromkeys(way, CONDUCTOR))
    for number in range(electrons):
        head = -number * RHYTHM
        cells[way[head]] = HEAD
        cells[way[head - 1]] = TAIL

    ports: dict[str, Port] = {}
    # What belongs to the wires that will be connected.
    free: set[Point] = set()
    for name, exit in exits.items():
        dx, dy = DIRECTIONS[exit.side]
        port = (exit.cell[0] + dx, exit.cell[1] + dy)
        wire = (port[0] + dx, port[1] + dy)
        # An electron that is at the exit just now is in both wires.
        cells[port] = HEAD if cells[exit.cell] == HEAD else CONDUCTOR
        ports[name] = Port(name, inside(port), (dx, dy))
        free |= {wire, *around(wire)}
    empty = {point for cell in cells for point in around(cell)} - cells.keys() - free

    return Variant(
        width=width + 2,
        height=height + 2,
        cells=cells.map(inside),
        reserved=frozenset(map(inside, empty)),
        inputs={},
        outputs=ports,
        delay={name: exit.delay for name, exit in exits.items()},
        period=Period(RHYTHM, RHYTHM),
        clocked=True,
    )
