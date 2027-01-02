"""WireWorld in WireWorld, the second step: a loop of four cells with an electron that goes around for ever.

This is the smallest clock that there is in WireWorld. The cells touch only at their corners, and the electron needs four
generations for a round:

      1
    4   2
      3

Each of these cells is the circuit of cell.py, turned by 90 degrees more than the one before it, and each second one is flipped as in a
row. So the heads leave two of them inside of the loop and the other two outside, and this is where the time gets interesting. The
wires outside are longer: a head needs 102 generations from the cell 1 to 2, and only 54 from 2 to 3. A generation inside
takes 78. So the cells 2 and 4 are always 24 generations late, and as the way from them is shorter by the same, the others are
not. After the whole round there is nothing left of it: 102 + 54 + 102 + 54 is four times 78.

In a loop it matters where an electron goes. A head alone would go both ways, as in a row, and both halves would meet in the
cell 3 and be gone. So the cell 4, behind the head, begins as a tail.
"""

from cell import PERIOD, add_cell, heads_inside, heads_of_wire, join, show

from wirematrix import Circuit

# Where each cell is, and how far it is turned.
PLACES = {'1': (0, 0, 0), '2': (43, 25, 90), '3': (3, 48, 180), '4': (-40, 23, 270)}
# The same loop in the WireWorld outside.
WIRE = {'1': (1, 0), '2': (2, 1), '3': (1, 2), '4': (0, 1)}


def loop(name: str, heads: list[str], tails: list[str]) -> Circuit:
    """The heads are in the cells 1 and 3, and the tails in 2 and 4. A head in a late cell would have to start later too, and there is
    no wire in front of the gate where its signal could wait for so long.
    """
    assert {*heads} <= {'1', '3'} and {*tails} <= {'2', '4'}
    circuit = Circuit(name, period=PERIOD)

    cells = {
        number: add_cell(circuit, number, x, y, turned, flipped=turned % 180 == 0)
        for number, (x, y, turned) in PLACES.items()
    }

    for number, following in zip('1234', '2341', strict=True):
        join(cells[number], cells[following])

    for number in heads:
        cells[number].put_head()
    for number in tails:
        cells[number].put_tail()
    return circuit


circuit = loop('Loop', ['1'], ['4'])

if __name__ == '__main__':
    show(heads_inside(circuit, 9), heads_of_wire(WIRE, ['1'], ['4'], 9), [*PLACES])
