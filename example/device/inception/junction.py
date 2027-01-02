"""WireWorld in WireWorld, the third step: three wires that meet in a cell.

        3
        |
        4
      /   \\
    1       2

An electron that comes along one of the wires goes on in both of the others. This is how a wire parts in WireWorld. Two electrons
that come together leave as one in the third wire. But three stop each other, as a cell with three heads around it stays dark. An
Xor of WireWorld is made of this.

In a row "one or two heads" was an OR gate, as a third one could never come. The cell 4 here has to tell two from three. But
"one or two of three" is the same as "not all of them are equal", and there is a gate for this. The rest of the cell is as in cell.py.

The other news is that wires have to cross. Each neighbour needs a wire from the cell and another one back to it. Two
neighbours fit, one at each side, with the gate for the heads that come at the top and the way out of the cell at the bottom. A
third one has to reach the top and the bottom as well, and there is always a wire of another neighbour in between. Here it is
the news from the cell 4 to 3 that goes across the one from 2 to 4.

Three ways there and three ways back have to take the same time, or electrons that start together would not meet. A way with a
crossing is longer, so the news for the cell 3 leaves the gate on a wire of its own. All the ways take 78 generations, but for those of
the cell 2: it is always 6 generations early, and nobody inside can notice that.
"""

import sys

from cell import PERIOD, add_cell, heads_inside, heads_of_wire, show
from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import Cross, Lamp, Nimply, NotAllEqual, Or, Shift

# The same cells in the WireWorld outside. Those at the ends do not touch each other.
WIRE = {'1': (0, 2), '2': (2, 2), '3': (1, 0), '4': (1, 1)}
NAMES = [*WIRE]
HEADS = ['1']
# How much later the other cells are than the cell 2.
LATE = 6


def junction(name: str, heads: list[str]) -> Circuit:
    circuit = Circuit(name, period=PERIOD)

    # The cell in the middle, with the same parts as the others, but for the gate at the top and the second way out.
    near = circuit.add(NotAllEqual(), at=(1, -4), orientation='r90')
    gate = circuit.add(Nimply(), at=(-3, 10), orientation='r90')
    head = circuit.add(Shift(1, PERIOD), at=(-10, 22), orientation='r90')
    late = circuit.add(Shift(1, PERIOD), at=(-20, 7), orientation='m90')
    tail = circuit.add(Shift(9, PERIOD), at=(-40, 2), orientation='r270')
    busy = circuit.add(Or(), at=(-12, -3), orientation='m180')
    above = circuit.add(Shift(1, PERIOD), at=(8, 14), orientation='m270')
    cross = circuit.add(Cross(), at=(18, -13), orientation='r180')

    near.Y >> gate.A
    busy.Y >> gate.B
    fresh = gate.Y >> head.A
    head.Y >> late.A
    late.Y >> busy.A
    late.Y >> tail.A
    tail.Y >> busy.B

    lamp = circuit.add(Lamp(), at=(19, 23), orientation='r270')
    head.Y >> lamp.A
    circuit.add_label('4', lamp)

    # Its neighbours. Each of them is the end of a wire, so it has one input that is not used.
    ends = {
        '1': add_cell(circuit, '1', -38, -2, flipped=True),
        '2': add_cell(circuit, '2', 36, -1, turned=270),
        '3': add_cell(circuit, '3', 18, -20, turned=180, late=1, tail=(5, -42)),
    }

    head.Y >> ends['1'].after
    ends['1'].head >> near.C
    head.Y >> ends['2'].before
    ends['2'].head >> cross.B
    cross.Z >> near.A
    fresh_above = gate.Y >> above.A
    above.Y >> cross.A
    cross.Y >> ends['3'].before
    ends['3'].head >> near.B
    circuit.ground(ends['1'].before)
    circuit.ground(ends['2'].after)
    circuit.ground(ends['3'].after)

    for number in heads:
        if number in ends:
            ends[number].put_head(late=0 if number == '2' else LATE)
        else:
            for wire in (fresh, fresh_above):
                wire.put(12 - LATE)

    # It also keeps some room at the left, which the wires need.
    circuit.add_label('JUNCTION', at=(-84, 32))
    return circuit


circuit = junction('Junction', HEADS)

if __name__ == '__main__':
    opts = GetOpt().option('heads=s', default=','.join(HEADS)).parse()
    heads: list[str] = opts.heads.split(',') if opts else []
    if not opts or sys.argv[1:] or not heads or len({*heads}) < len(heads) or not {*heads} <= {*NAMES}:
        raise SystemExit('Usage: junction.py [--heads <some of 1 to 4, as 1,2>]')

    circuit = junction('Junction', heads)
    show(heads_inside(circuit, 4), heads_of_wire(WIRE, heads, [], 4), NAMES)
