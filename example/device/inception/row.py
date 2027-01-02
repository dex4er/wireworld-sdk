"""WireWorld in WireWorld, the first step: a wire of five cells, and an electron that runs along it.

Each cell is a circuit of its own, as cell.py describes it, with a lamp that gets light when the cell is a head. The electron
starts in the first one:

    1 <---> 2 <---> 3 <---> 4 <---> 5
    #

What goes from cell to cell is only the news that one of them is a head, and it goes both ways. Nobody tells the electron to run to the
right. The cell 1 hears from the cell 2 as well, but it is a tail at that moment, so it does not become a head again.

With --heads there are more electrons, or one in another place. Two that come from both ends meet and are gone, as there is
only a tail on each side then. And a head in the middle goes both ways, because it has no tail that would stop it on one side.
"""

import sys

from cell import PERIOD, add_cell, heads_inside, heads_of_wire, join, show
from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit

CELLS = 5
NAMES = [str(number + 1) for number in range(CELLS)]
# From one cell to the next one. It makes the way there as long as the one within a cell.
APART = 47
HEADS = ['1']


def row(name: str, heads: list[str]) -> Circuit:
    circuit = Circuit(name, period=PERIOD)

    cells = [add_cell(circuit, NAMES[n], n * APART, 0, flipped=n % 2 == 1) for n in range(CELLS)]

    for cell, following in zip(cells, cells[1:], strict=False):
        join(cell, following)
    # Both ends have a neighbour on one side only.
    circuit.ground(cells[0].before)
    circuit.ground(cells[-1].after)

    for name in heads:
        cells[NAMES.index(name)].put_head()
    return circuit


circuit = row('Row', HEADS)

if __name__ == '__main__':
    opts = GetOpt().option('heads=s', default=','.join(HEADS)).parse()
    heads: list[str] = opts.heads.split(',') if opts else []
    if not opts or sys.argv[1:] or not heads or len({*heads}) < len(heads) or not {*heads} <= {*NAMES}:
        raise SystemExit(f'Usage: row.py [--heads <some of 1 to {CELLS}, as 1,4>]')

    circuit = row('Row', heads)
    places = {name: (number, 0) for number, name in enumerate(NAMES)}
    show(heads_inside(circuit, CELLS + 1), heads_of_wire(places, heads, [], CELLS + 1), NAMES)
