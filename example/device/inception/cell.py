"""A cell of a wire of WireWorld, made of gates in WireWorld. row.py and loop.py put such cells side by side.

The rule of WireWorld has three lines for a wire:

- A conductor becomes the head of an electron when one or two of its neighbours are heads.
- A head becomes a tail.
- A tail becomes a conductor again.

A cell of a plain wire has only two neighbours, so "one or two" means "any of them", and this is an OR gate. The other two
lines tell what cannot become a head: what is a head or a tail already. So this is the whole rule as a circuit:

    left ----->+----+
               | OR |----->+---------+
    right ---->+----+      | and not |-----+-----> head, for both neighbours
                     +---->+---------+     |
                     |                     |
                   +----+                  |
                   | OR |<---- head <------+
                   |    |                  |
                   |    |<---- tail <------+  one generation later
                   +----+

It looks as if something had to remember the head and the tail, and a clock had to tell all the cells when the next
generation begins. A chip needs them, two flip-flops in each cell. Here there is neither of them:

- The wires are the memory. A head leaves the gate, and when its signal comes back, it is the head of one generation ago. The
  tail is the same signal, which has gone a longer way and comes one generation after it.

- The clock is the length of the wires. One generation inside is the time in which a signal gets from the gate back to the
  gate, ROUND generations of the WireWorld outside.

So all the ways have to take the same time: the one of a head back to its own gate, and the one to the gate of a neighbour.
If a way was 6 generations longer, two heads that have to meet would miss each other. There is one exception. The way to a
neighbour may be longer when the way back from it is shorter by the same. This neighbour is late then, but always by the same
time, and nobody inside can notice that.

A wire at rest has no signals at all, not even in the gates. The rule never makes a head out of nothing, and neither does a
gate that says "A and not B".
"""

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass

from wirematrix import CONDUCTOR, HEAD, TAIL, Circuit, Grid
from wirematrix.circuit import Connection, Endpoint, Part
from wirematrix.entity import Model
from wirematrix.library import Lamp, Nimply, Or, Shift

PERIOD = 6
ROUND = 78

# Where a point of the drawing of a cell goes when it is turned clockwise.
TURNS: dict[int, Callable[[int, int], tuple[int, int]]] = {
    0: lambda x, y: (x, y),
    90: lambda x, y: (-y, x),
    180: lambda x, y: (-x, -y),
    270: lambda x, y: (y, -x),
}


@dataclass
class Cell:
    """What the other cells need of it, and where its electron is put at the start."""

    head: Endpoint
    # From the neighbour before it, which is at the left, and from the next one.
    before: Endpoint
    after: Endpoint
    # The wire from the gate, and the two from the delay, to the gate and to the place where the head becomes the tail.
    fresh: Connection
    gone: tuple[Connection, Connection]

    def put_head(self, late: int = 0) -> None:
        """At the end of the wire, or so many generations before it, up to 6."""
        self.fresh.put(7 - late)

    def put_tail(self) -> None:
        """The head of one generation ago, which is this far on its way when the next cell gets its own one."""
        for wire in self.gone:
            wire.put(6)


def add_cell(
    circuit: Circuit,
    name: str,
    x: int,
    y: int,
    turned: int = 0,
    flipped: bool = False,
    late: int = 3,
    tail: tuple[int, int] = (4, -34),
) -> Cell:
    """A cell with its lamp. A turn goes around the point, clockwise, so after 90 degrees the next cell is below it.

    Heads come in at the top and leave at the bottom. Each second cell is flipped: a head goes from the bottom of this one
    straight to the next one, whose inputs are at the bottom, and comes back from there at the top. So no wires cross.

    The last two are the delays that bring the head back to the gate, in periods, and the column of the second one. A cell that gets
    heads through a crossing needs others: its gates work later then, and the wires between them are longer.
    """

    def add(element: Model, left: int, top: int, orientation: str) -> Part:
        side, angle = orientation[0], int(orientation[1:])
        if flipped:
            side, angle = 'm' if side == 'r' else 'r', 180 - angle
        part = circuit.add(element, at=(0, 0), orientation=f'{side}{(angle + turned) % 360}')
        width, height = part.variant.width, part.variant.height
        if turned in (90, 270):
            width, height = height, width
        corners = [(left, top), (left + width - 1, top + height - 1)]
        if flipped:
            corners = [(column, -row) for column, row in corners]
        columns, rows = zip(*(TURNS[turned](*corner) for corner in corners), strict=True)
        part.move((x + min(columns), y + min(rows)))
        return part

    # The gates, and the delays that make the ways long enough.
    near = add(Or(), 0, 0, 'r90')
    gate = add(Nimply(), 2, 9, 'r90')
    head = add(Shift(1, PERIOD), -4, 16, 'r90')
    gone = add(Shift(late, PERIOD), -24, 9, 'r0')
    older = add(Shift(tail[0], PERIOD), tail[1], 10, 'r90')
    busy = add(Or(), -6, 8, 'm180')

    near.Y >> gate.A
    busy.Y >> gate.B
    fresh = gate.Y >> head.A
    head.Y >> gone.A
    back = (gone.Y >> busy.A, gone.Y >> older.A)
    older.Y >> busy.B

    # What shows a head.
    lamp = add(Lamp(), 11, 11, 'm180')

    head.Y >> lamp.A

    circuit.add_label(name, lamp)
    return Cell(head.Y, before=near.B, after=near.A, fresh=fresh, gone=back)


def join(cell: Cell, following: Cell) -> None:
    """Make neighbours of two cells, so that each one gets the heads of the other."""
    cell.head >> following.before
    following.head >> cell.after


def heads_inside(circuit: Circuit, generations: int, outside: int = ROUND, early: int = 0) -> list[set[str]]:
    """Which lamps get light in each generation of the WireWorld inside, which takes so many outside.

    Some cells may be early, by so many generations at most.
    """
    simulation = circuit.simulate()
    found: list[set[str]] = []
    for generation in range(generations):
        lit: set[str] = set()
        for _ in range(0 if generation else early, outside, PERIOD):
            simulation.run(PERIOD)
            lit |= {name.partition('.')[0] for name, on in simulation.shows.items() if on}
        found.append(lit)
    return found


def heads_of_wire(
    places: Mapping[str, tuple[int, int]], heads: Collection[str], tails: Collection[str], generations: int
) -> list[set[str]]:
    """The same for a real wire, with one cell for each of these."""
    states = {name: HEAD if name in heads else TAIL if name in tails else CONDUCTOR for name in places}
    grid = Grid({place: states[name] for name, place in places.items()})
    return [
        {name for name, place in places.items() if grid.run(generation)[place] == HEAD}
        for generation in range(generations)
    ]


def show(inside: list[set[str]], wire: list[set[str]], names: Collection[str], outside: int = ROUND) -> None:
    """Print both side by side, with a line for each generation."""
    print(f'{"":10}  {"inside":{2 * len(names)}} a wire')
    for generation, both in enumerate(zip(inside, wire, strict=True)):
        columns = (' '.join('#' if name in heads else '.' for name in names) for heads in both)
        print(f'{generation * outside:4} {generation:4}   {"   ".join(columns)}')
