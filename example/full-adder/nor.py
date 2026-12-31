"""A full adder of nine NOR gates.

NOR is enough for everything, so an adder can be made of it alone. This is the usual circuit, as Wikipedia shows it:
https://en.wikipedia.org/wiki/File:Full_Adder_using_NOR_gates.svg

It looks different from the one of two half adders, but it has the same plan. Two equal blocks stand one behind the other,
and a single gate joins what is left for the carry:

- A block has four gates and tells whether its two signals are the same (XNOR). That is the opposite of a sum. The second block
  compares this answer with the carry that comes in, so it turns the result over once more, and it is the right sum of all three.

- The first gate of a block knows already that neither of its signals is there. The half adder gives its carry in that place, and
  here it is the opposite, the cases without a carry. There is none when neither A nor B is 1, and none when only one of them
  is and no carry comes in. The ninth gate gives a carry when it is neither of these.

How it is built in WireWorld:

- On paper three wires cross. Here one crossing in each block is enough, the same number as with half adders: the
  signal "neither" leaves the block across the wire of one of its own gates.

- NOR gives 1 for no signals at all, so each gate has a clock inside, and the whole adder works only in its rhythm, of
  6 or 4 generations. The adder of half adders for 5 and more has no clock.
"""

from circuit import alarm, answer

from wireworld import Circuit, Endpoint
from wireworld.library import Cross, Nor


def nor(a: Endpoint, b: Endpoint) -> Endpoint:
    gate = a.circuit.add(Nor)
    a >> gate.A
    b >> gate.B
    return gate.Y


def xnor(name: str, period: int) -> Circuit:
    """Same is A xnor B, and Neither is A nor B."""
    circuit = Circuit(name, period=period)
    a, b = circuit.add_input('A'), circuit.add_input('B')

    neither = nor(a, b)
    # Only B, and only A.
    only_b, only_a = nor(a, neither), nor(neither, b)

    cross = circuit.add(Cross)
    neither >> cross.A
    only_a >> cross.B

    nor(only_b, cross.Z) >> circuit.add_output('Same')
    cross.Y >> circuit.add_output('Neither')
    return circuit


def nor_full_adder(name: str, period: int, lamps: bool = False) -> Circuit:
    """A + B + CarryIn, as Sum and Carry, with lamps on the inputs when it is there to be seen."""

    def show(signal: Endpoint) -> Endpoint:
        return alarm(signal) if lamps else signal

    circuit = Circuit(name, period=period)
    carry_in, a, b = (circuit.add_input(pin) for pin in ('CarryIn', 'A', 'B'))
    first, second = circuit.add(xnor('First', period)), circuit.add(xnor('Second', period))
    total, carry = circuit.add_output('Sum'), circuit.add_output('Carry')

    show(a) >> first.A
    show(b) >> first.B
    show(carry_in) >> second.A
    first.Same >> second.B
    second.Same >> total
    nor(second.Neither, first.Neither) >> carry

    for text, place in (('CIN', carry_in), ('A', a), ('B', b), ('SUM', total), ('CARRY', carry)):
        circuit.add_label(text, place)

    circuit.input.update(A=True, B=True, CarryIn=True)
    return circuit


circuits = [
    nor_full_adder('NorFullAdder', period=6, lamps=True),
    # For sums that follow every 4 generations.
    nor_full_adder('FastNorFullAdder', period=4, lamps=True),
]

if __name__ == '__main__':
    circuits = answer('nor.py', circuits)
