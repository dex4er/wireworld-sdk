"""Two numbers are added and subtracted bit by bit, as on paper, and one of the differences is below zero.

    A  13  ---> +-----+                 B   6  ---> +-----+
                | add | ---> 19                     | sub | ---> -7
    B   6  ---> +-----+                 A  13  ---> +-----+

An adder and a subtractor are almost the same thing. Both look at a pair of bits and at what is left from the pair before, and the bit of the answer is 1 when an odd number of these three is 1. They differ in what they keep:

    A  B    the adder keeps a carry    the subtractor keeps a borrow
    0  0    none                       as before
    0  1    as before                  there is one
    1  0    as before                  none
    1  1    there is one               as before

13 - 6 and 6 - 13, from the right to the left. The places between the first one and these five are left out, as they are all alike:

    borrow  0  0 1 1 0 0           borrow  1  1 0 0 1 0
    A       1  0 1 1 0 1   13      A       1  0 0 1 1 0    6
    B       0  0 0 1 1 0    6      B       0  0 1 1 0 1   13
    D       1  0 0 1 1 1    7      D       0  1 1 0 0 1   -7

The first column is a place more than the numbers need. An adder puts its last carry there. For a subtractor A has a 1 in this place, as if somebody lent it 256 before it begins. If it did not
need the loan, the 1 comes out again, and the other places are the answer: 1 0000 0111 is 256 and 7. If it is gone, the answer is below zero, and the loan has to be taken off: 0 1111 1001 is 249, and 249 - 256
is -7. Computers keep such numbers without the first place, and call it "two's complement".

How it is built in WireWorld:

- The numbers go around in loops, with the lowest bit first. 8 bits and the place more make 9 places, 6 generations each. The loops of A are different for the adder and for the subtractors.

- Each place decides by itself what happens to the carry or to the borrow, or it leaves it as it is. So nothing has to go back through the gates, and the next bits come as fast as the flip-flop takes
  them.

- The wires behind them are as long as an answer, so it stands there as one writes it.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit
from wireworld.library import BitSequence, SerialAdder, SerialSubtractor

BITS = 8
TOP = 1 << BITS
# One more for the carry or for the loan.
PLACES = BITS + 1
STEP = 6
ROUND = PLACES * STEP
A, B = 13, 6
# The element for each operation, its output, and what is lent to the first number.
OPERATIONS = {'add': (SerialAdder, 'S', 0), 'sub': (SerialSubtractor, 'D', TOP)}


def arithmetic(name: str, a: int, b: int) -> Circuit:
    """A row for A + B, for A - B and for B - A, with the numbers at the left and the answer on its way to the right."""
    circuit = Circuit(name, period=STEP)
    rows = (('Sum', 'add', 'A', a, 'B', b), ('Difference', 'sub', 'A', a, 'B', b), ('Reverse', 'sub', 'B', b, 'A', a))
    for number, (answer, operation, first, x, second, y) in enumerate(rows):
        top = 40 * number
        kind, output, loan = OPERATIONS[operation]
        upper = circuit.add(BitSequence(x + loan, PLACES, STEP), at=(0, top))
        lower = circuit.add(BitSequence(y, PLACES, STEP), at=(0, top + 16))
        element = circuit.add(kind, at=(40, top + (4 if operation == 'add' else 12)), variant=1)
        row = element.ports[output].at[1]

        upper.Q >> element.A
        lower.Q >> element.B
        element.ports[output] >> circuit.add_output(answer, at=(130, row))

        circuit.add_label(first, at=(-5, top + 2), of=upper)
        circuit.add_label(second, at=(-5, top + 18), of=lower)
        circuit.add_label(operation.upper(), at=(80, row + 3), of=element)
    return circuit


def answers(circuit: Circuit) -> dict[str, int]:
    """The numbers that come out, with the first place."""
    delay = circuit.element.variants[0].delay
    simulation = circuit.simulate()
    simulation.run(2 * ROUND + max(delay.values()))
    return {
        name: sum((ROUND + delay[name] + place * STEP in simulation.history[name]) << place for place in range(PLACES))
        for name in delay
    }


circuit = arithmetic('Arithmetic', A, B)

if __name__ == '__main__':
    opts = GetOpt().option('a=i', default=A).option('b=i', default=B).parse()
    if not opts or sys.argv[1:] or not 0 <= opts.a < TOP or not 0 <= opts.b < TOP:
        raise SystemExit(f'Usage: circuit.py [-a <0 to {TOP - 1}>] [-b <0 to {TOP - 1}>]')

    circuit = arithmetic('Arithmetic', opts.a, opts.b)
    found = answers(circuit)
    for text, bits, loan in (
        ('A', opts.a, 0),
        ('B', opts.b, 0),
        ('A + B', found['Sum'], 0),
        ('A - B', found['Difference'], TOP),
        ('B - A', found['Reverse'], TOP),
    ):
        print(f'{text:5}  {bits >> BITS} {bits % TOP:0{BITS}b}  {bits - loan:4}')
