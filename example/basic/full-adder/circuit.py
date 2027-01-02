"""A full adder: it adds two bits and the carry from the digit before.

On paper we add from the right, digit by digit, and each time there may be something to carry to the next one. So a
digit needs three inputs, A, B and the carry that comes in, and two outputs, its own digit and the carry that goes on.
The largest sum is 1 + 1 + 1 = 11, which is 3 in binary, so one carry is always enough.

It is made of two half adders. The first one adds A and B, the second one adds the carry to their sum. Any of them may
give a carry, but never both: when the first one does, its sum is 0, and with 0 the second one has nothing to carry.
So a simple OR joins the two carries.

How it is built in WireWorld:

- Wires that cross are expensive, so the order of inputs matters. With the carry above A and B, the only crossings are
  the ones inside of the half adders.

- The second half adder has to wait for the first one. So the wire of the carry that comes in is as long as the whole
  way of A and B through the first half adder, and its electron arrives together with their sum.

- As the half adder, it comes in two versions: a small one, for sums that follow every 5 generations, and a larger one
  for every 4, in the rhythm of NAND and NOR.
"""

import sys
from functools import partial
from itertools import product

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Composite, Endpoint, Input, Output, choose
from wirematrix.library import Alarm, And, Cross, Or, Xor


def half_adder(period: int | None = None) -> Circuit:
    circuit = Circuit('HalfAdder', period=period)
    a, b = circuit.add_input('A'), circuit.add_input('B')
    cross, xor, both = circuit.add(Cross), circuit.add(Xor), circuit.add(And)

    a >> xor.A
    a >> cross.A
    b >> cross.B
    b >> both.B
    cross.Z >> xor.B
    cross.Y >> both.A

    xor.Y >> circuit.add_output('Sum')
    both.Y >> circuit.add_output('Carry')
    return circuit


class HalfAdder:
    """A + B: Sum is their XOR, and Carry is their AND. It is described in example/basic/half-adder."""

    A: Input
    B: Input
    Sum: Output
    Carry: Output

    shapes = [Composite(half_adder), Composite(partial(half_adder, period=4))]

    def logic(self) -> None:
        self.Sum = self.A != self.B
        self.Carry = self.A and self.B


def alarm(signal: Endpoint, rings: int = 1) -> Endpoint:
    """The same signal behind rings, which stay lit when it was 1."""
    ring = signal.circuit.add(Alarm(rings))
    signal >> ring.A
    return ring.Y


def full_adder(name: str, period: int | None = None, lamps: bool = False) -> Circuit:
    """A + B + CarryIn, as Sum and Carry, with lamps when it is not a part of something larger."""

    def show(signal: Endpoint) -> Endpoint:
        return alarm(signal) if lamps else signal

    circuit = Circuit(name, period=period)
    carry_in, a, b = (circuit.add_input(pin) for pin in ('CarryIn', 'A', 'B'))
    first, second, either = circuit.add(HalfAdder), circuit.add(HalfAdder), circuit.add(Or)
    total, carry = circuit.add_output('Sum'), circuit.add_output('Carry')

    show(a) >> first.A
    show(b) >> first.B
    show(carry_in) >> second.A
    first.Sum >> second.B
    show(second.Sum) >> total
    second.Carry >> either.A
    first.Carry >> either.B
    show(either.Y) >> carry

    for text, place in (
        ('CIN', carry_in),
        ('A', a),
        ('B', b),
        ('HALF ADDER 1', first),
        ('HALF ADDER 2', second),
        ('OR', either),
        ('SUM', total),
        ('CARRY', carry),
    ):
        circuit.add_label(text, place)

    # 1 + 1 + 1, so all the lamps will be lit.
    circuit.input.update(A=True, B=True, CarryIn=True)
    return circuit


def answer(script: str, circuits: list[Circuit]) -> list[Circuit]:
    """Print the results of the circuits that are named, for the bits of the options or for all of them."""
    getopt = GetOpt()
    for name in ('a', 'b', 'carry-in'):
        getopt.option(f'{name}=i', choices=[0, 1])
    opts = getopt.parse()
    if not opts:
        raise SystemExit(f'Usage: {script} [-a <0 or 1>] [-b <0 or 1>] [--carry-in <0 or 1>] [circuit...]')
    given = (opts.a, opts.b, opts.carry_in)
    triples = list(product((0, 1), repeat=3))
    if given != (None, None, None):
        triples = [(opts.a or 0, opts.b or 0, opts.carry_in or 0)]

    circuits = choose(circuits, sys.argv[1:])
    for circuit in circuits:
        shape = circuit.element.variants[0]
        print(f'{circuit.name}, a result each {shape.period} generations:')
        for a, b, carry_in in triples:
            circuit.input.update(A=bool(a), B=bool(b), CarryIn=bool(carry_in))
            total, carry = (circuit.simulate().run(shape.delay[name])[name] for name in ('Sum', 'Carry'))
            print(f'  {a} + {b} + {carry_in} = {carry:d}{total:d}')
    return circuits


circuits = [
    full_adder('FullAdder', lamps=True),
    # For sums that follow every 4 generations.
    full_adder('FullAdderFor4', period=4, lamps=True),
]

if __name__ == '__main__':
    circuits = answer('circuit.py', circuits)
