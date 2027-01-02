"""WireWorld in WireWorld, the last step: a whole gate, the Not.

The pattern inside is the third shape of Not in the library, with 17 cells. Here the cells have names:

          1
        6   2
        5   3
      11  4
    12      7
    13  10  8
      14   9
    A   10  Y

The ring at the top is a clock. Its electron goes around in 6 generations, and each time it sends one down on both sides. The right way is
two cells shorter. So the electron on this side is the first one at the bottom. It goes out through Y, and lights both cells 10 as well.
The one on the left comes to 13 at this moment, and now there are three heads around 14. This is too many, and it ends there.

An electron from A changes who is the first one. It lights 14 and then both cells 10, and now it is the one on the right that
finds three heads around 9. So nothing comes out at Y. Not is made of nothing but this: three heads are too many.

Both cells 10 have the same neighbours, so they are in the same state for ever. Here they are a single circuit, whose head counts twice. So there
are 16 circuits for the 17 cells.

Each of them is one from tiles.py, turned or mirrored so that its sides look at its neighbours. On every way from cell to cell there is a
Shift, and it does two things. It tells that what comes out of it belongs to a later moment. And it makes up for the distance, so that near
neighbours do not hear the news too early. A generation inside takes 102 generations for each cell, but they do not all begin it at the same moment: some are
up to 35 generations later than others, and nobody inside can notice that.
"""

import sys

from cell import heads_inside, show
from Pyjo.GetOpt import GetOpt
from tiles import JUNCTION, PERIOD, PLAIN, ROUND, TWINS, Kind, tile

from wirematrix import CONDUCTOR, HEAD, TAIL, Circuit, Grid
from wirematrix.library import BitSequence, Shift

# What comes to A, one bit for each round of the clock inside.
BITS = '10'
# The source has always so many, or its loop and the way to A would be others. A single one comes twice.
ROUNDS = 2

# The clock inside, in generations inside.
CLOCK = 6

# Each cell, with the place of its circuit.
CELLS: dict[str, tuple[Kind, int, int, str]] = {
    '1': (PLAIN, 156, 3, 'm180'),
    '2': (PLAIN, 205, 0, 'm90'),
    '3': (PLAIN, 207, 48, 'm270'),
    '4': (JUNCTION, 187, 96, 'm180'),
    '5': (JUNCTION, 117, 75, 'm0'),
    '6': (PLAIN, 99, 23, 'r270'),
    '7': (PLAIN, 206, 150, 'r90'),
    '8': (PLAIN, 181, 205, 'm270'),
    '9': (TWINS, 181, 257, 'm0'),
    '10': (PLAIN, 126, 270, 'r180'),
    '11': (PLAIN, 83, 126, 'm90'),
    '12': (PLAIN, 75, 178, 'm270'),
    '13': (PLAIN, 71, 227, 'r90'),
    '14': (TWINS, 48, 279, 'r0'),
    'A': (PLAIN, 0, 271, 'm180'),
    'Y': (PLAIN, 263, 273, 'm180'),
}

# Next to the lamps.
LABELS = {
    '1': (173, 8),
    '2': (210, 17),
    '3': (241, 62),
    '4': (236, 106),
    '5': (120, 111),
    '6': (133, 40),
    '7': (211, 164),
    '8': (215, 219),
    '9': (191, 283),
    '10': (144, 270),
    '11': (84, 144),
    '12': (110, 191),
    '13': (71, 240),
    '14': (84, 312),
    'A': (16, 276),
    'Y': (279, 278),
}

# The neighbours, with the side at which each one has the other, and what makes both ways between them long enough: so many
# periods, at this place.
Wait = tuple[int, int, int, str]
NEIGHBOURS: list[tuple[str, int, str, int, Wait, Wait]] = [
    ('1', 1, '6', 2, (2, 121, 16, 'r180'), (3, 143, 20, 'r0')),
    ('2', 2, '1', 2, (3, 195, 9, 'r90'), (3, 195, -2, 'm180')),
    ('3', 1, '2', 1, (2, 235, 36, 'r180'), (2, 214, 41, 'm180')),
    ('4', 2, '3', 2, (3, 225, 84, 'm0'), (2, 242, 101, 'r90')),
    ('5', 1, '4', 1, (1, 176, 120, 'm180'), (1, 175, 85, 'r180')),
    ('6', 1, '5', 3, (2, 133, 63, 'r90'), (2, 122, 63, 'r270')),
    ('4', 3, '7', 1, (2, 232, 139, 'm270'), (1, 210, 143, 'r270')),
    ('7', 2, '8', 1, (3, 198, 193, 'r90'), (4, 220, 194, 'r270')),
    ('8', 2, '9', 3, (2, 214, 243, 'r180'), (3, 193, 248, 'r270')),
    ('5', 2, '11', 2, (3, 110, 114, 'r90'), (3, 100, 91, 'r270')),
    ('11', 1, '12', 1, (3, 87, 165, 'r90'), (3, 106, 164, 'r270')),
    ('12', 2, '13', 1, (3, 105, 219, 'r90'), (3, 75, 215, 'r0')),
    ('13', 2, '14', 3, (2, 73, 267, 'r90'), (3, 90, 266, 'm90')),
    ('A', 2, '14', 1, (3, 37, 281, 'm270'), (3, 39, 302, 'r270')),
    ('14', 2, '10', 2, (3, 112, 300, 'm180'), (3, 111, 278, 'm270')),
    ('10', 1, '9', 2, (2, 168, 262, 'm180'), (1, 172, 289, 'r180')),
    ('9', 1, 'Y', 1, (2, 253, 288, 'r0'), (2, 252, 268, 'r180')),
]

# The same cells in the WireWorld outside, and the other one of both cells 10.
WIRE = {
    '1': (3, 0),
    '2': (4, 1),
    '3': (4, 2),
    '4': (3, 3),
    '5': (2, 2),
    '6': (2, 1),
    '7': (4, 4),
    '8': (4, 5),
    '9': (3, 6),
    '10': (2, 5),
    '11': (1, 3),
    '12': (0, 4),
    '13': (0, 5),
    '14': (1, 6),
    'A': (0, 7),
    'Y': (4, 7),
}
TWIN = (2, 7)

# The place of the first bit in the source. It takes this long to get from there to A, just in time for the second round of the clock.
FIRST = 83
# Lamps of some cells get light a little before the moment in which the others begin a generation.
EARLY = 12


def number(bits: str, places: int) -> int:
    """The bits with so many places for each, of which all the others are empty."""
    return sum(1 << place * places + FIRST for place, bit in enumerate(bits[:ROUNDS]) if bit == '1')


def inverter(name: str, bits: str) -> Circuit:
    circuit = Circuit(name, period=PERIOD)

    # The electron of the clock inside is in the cell 4, and its tail in 3.
    cells = {
        number: circuit.add(tile(number, kind, head=number == '4', tail=number == '3'), at=(x, y), orientation=turned)
        for number, (kind, x, y, turned) in CELLS.items()
    }

    for first, side, second, other, there, back in NEIGHBOURS:
        for source, out, sink, into, (periods, x, y, turned) in (
            (first, side, second, other, there),
            (second, other, first, side, back),
        ):
            wait = circuit.add(Shift(periods, PERIOD), at=(x, y), orientation=turned)
            cells[source].ports[f'Out{out}'] >> wait.A
            wait.Y >> cells[sink].ports[f'In{into}']

    # A is the end of a wire, and what comes along it is made here.
    places = CLOCK * ROUND // PERIOD
    source = circuit.add(BitSequence(number(bits * ROUNDS, places), ROUNDS * places, PERIOD), at=(20, 190))
    source.Q >> cells['A'].In1
    circuit.ground(cells['Y'].In2)

    for name, at in LABELS.items():
        circuit.add_label(name, at=at, of=cells[name])
    return circuit


def gate(bits: str, generations: int) -> list[Grid]:
    """The same pattern outside, in each generation. The first bit comes in the second round of the clock."""
    grid = Grid({place: CONDUCTOR for place in [*WIRE.values(), TWIN]} | {WIRE['4']: HEAD, WIRE['3']: TAIL})
    found: list[Grid] = []
    for generation in range(generations):
        turn, moment = divmod(generation, CLOCK)
        if turn and not moment and bits[(turn - 1) % len(bits)] == '1':
            grid[WIRE['A']] = HEAD
        found.append(grid)
        grid = grid.run(1)
    return found


def heads_of_gate(bits: str, generations: int) -> list[set[str]]:
    return [{name for name, place in WIRE.items() if grid[place] == HEAD} for grid in gate(bits, generations)]


circuit = inverter('Inverter', BITS)

if __name__ == '__main__':
    opts = GetOpt().option('bits=s', default=BITS).parse()
    if not opts or sys.argv[1:] or not 1 <= len(opts.bits) <= ROUNDS or {*opts.bits} - {*'01'}:
        raise SystemExit(f'Usage: inverter.py [--bits <up to {ROUNDS} of 0 and 1>]')

    circuit = inverter('Inverter', opts.bits)
    generations = CLOCK * (len(opts.bits) + 1) + 5
    inside = heads_inside(circuit, generations, ROUND, EARLY)
    show(inside, heads_of_gate(opts.bits, generations), [*CELLS], ROUND)
