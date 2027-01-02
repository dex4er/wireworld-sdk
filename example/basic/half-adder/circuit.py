"""A half adder: it adds two bits.

    A  B    Carry  Sum
    0  0      0     0      0 + 0 =  0
    0  1      0     1      0 + 1 =  1
    1  0      0     1      1 + 0 =  1
    1  1      1     0      1 + 1 = 10, which is 2 in binary

This is where logic becomes arithmetic. Two columns of the table are two gates that we know: Sum is XOR, and Carry is
AND. So a machine that knows nothing about numbers can add them.

It is only a half, as it has no place for a carry from the digit before. It can add the lowest digits, and for the
others two such halves make a full adder: see example/basic/full-adder.

How it is built in WireWorld:

- The crossing. Both gates need both inputs. With the inputs on one side and the outputs on the other, a wire of A has
  to get to the other side of a wire of B. In a real circuit it goes over it, on another layer. WireWorld is flat, so
  there is a special element for that, which is larger than the gates themselves: CROSS.

- The time. A signal that goes through the crossing is later than one that goes straight to the gate. The straight
  wires have loops to make up for it, so that both signals of a gate meet.

- Two versions. In the first one a new sum can start every 5 generations. The second one takes one every 4, in the
  rhythm of NAND and NOR, but gates for such dense signals are more complicated. So it is larger, and each answer
  takes longer, although more of them come in the same time. This choice, between a quick answer and many answers,
  comes back in every processor.
"""

import sys
from itertools import product

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Endpoint, choose
from wirematrix.library import Alarm, And, Cross, Xor


def alarm(signal: Endpoint) -> Endpoint:
    """The same signal behind a ring, which stays lit when it was 1."""
    ring = signal.circuit.add(Alarm)
    signal >> ring.A
    return ring.Y


def half_adder(name: str, period: int | None = None) -> Circuit:
    """A + B, as Sum and Carry."""
    circuit = Circuit(name, period=period)
    a, b = circuit.add_input('A'), circuit.add_input('B')
    cross, xor, both = circuit.add(Cross), circuit.add(Xor), circuit.add(And)
    total, carry = circuit.add_output('Sum'), circuit.add_output('Carry')

    shown_a, shown_b = alarm(a), alarm(b)
    shown_a >> xor.A
    shown_a >> cross.A
    shown_b >> cross.B
    shown_b >> both.B
    cross.Z >> xor.B
    cross.Y >> both.A
    alarm(xor.Y) >> total
    alarm(both.Y) >> carry

    for text, place in (
        ('A', a),
        ('B', b),
        ('CROSS', cross),
        ('XOR', xor),
        ('AND', both),
        ('SUM', total),
        ('CARRY', carry),
    ):
        circuit.add_label(text, place)

    # 1 + 1, so the lamp of the carry will be lit, and the one of the sum will not.
    circuit.input.update(A=True, B=True)
    return circuit


circuits = [
    half_adder('HalfAdder'),
    # For sums that follow every 4 generations.
    half_adder('FastHalfAdder', period=4),
]

if __name__ == '__main__':
    opts = GetOpt().option('a=i', choices=[0, 1]).option('b=i', choices=[0, 1]).parse()
    if not opts:
        raise SystemExit('Usage: circuit.py [-a <0 or 1>] [-b <0 or 1>] [circuit...]')
    pairs = list(product((0, 1), repeat=2))
    if (opts.a, opts.b) != (None, None):
        pairs = [(opts.a or 0, opts.b or 0)]

    circuits = choose(circuits, sys.argv[1:])
    for circuit in circuits:
        shape = circuit.element.variants[0]
        print(f'{circuit.name}, a result each {shape.period} generations:')
        for a, b in pairs:
            circuit.input.update(A=bool(a), B=bool(b))
            total, carry = (circuit.simulate().run(shape.delay[name])[name] for name in ('Sum', 'Carry'))
            print(f'  {a} + {b} = {carry:d}{total:d}')
