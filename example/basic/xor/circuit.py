"""A XOR gate: Y is 1 when A and B are different.

The light on a staircase works like this. There is a switch downstairs and one upstairs, and a change of either of
them changes the light, whatever the other one does.

    A  B    Y
    0  0    0
    0  1    1
    1  0    1
    1  1    0

In a computer it is everywhere: it gives the last digit of a sum, it tells whether two bits differ, and it inverts a
signal only when it is told to, as A xor 1 is not A.

How it works in WireWorld:

- A signal is an electron on a wire. The two of A and B stop each other when they meet in the gate, and a single one
  gets through.

- They have to meet, so both come to the gate in the same generation. An electron moves by one cell in each
  generation, whatever happens, so this means that both wires are equally long. When one signal is late, they miss
  each other, and something comes to Y although A and B are both 1.

- Y answers after as many generations as its signal has cells to go through. But the next pair of signals does not
  wait for that: it can follow 5 generations later, as the wires hold many signals at once.

- The rings are lamps. An electron is gone in a moment, so each wire has a ring where the first one leaves a copy that
  goes around for ever. At the end the picture shows what was on the inputs and what the answer is.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Endpoint, render_entity
from wirematrix.library import Alarm, Xor


def alarm(signal: Endpoint) -> Endpoint:
    """The same signal behind a ring, which stays lit when it was 1."""
    ring = signal.circuit.add(Alarm)
    signal >> ring.A
    return ring.Y


circuit = Circuit('XorWires')

a = circuit.add_input('A')
b = circuit.add_input('B')
xor = circuit.add(Xor)
y = circuit.add_output('Y')

alarm(a) >> xor.A
alarm(b) >> xor.B
alarm(xor.Y) >> y

circuit.add_label('A', a)
circuit.add_label('B', b)
circuit.add_label('XOR', xor)
circuit.add_label('Y', y)

# 1 xor 0, so the lamps of A and of Y will be lit.
circuit.input['A'] = True

if __name__ == '__main__':
    opts = GetOpt().option('a=i', default=1, choices=[0, 1]).option('b=i', default=0, choices=[0, 1]).parse()
    if not opts or sys.argv[1:]:
        raise SystemExit('Usage: circuit.py [-a <0 or 1>] [-b <0 or 1>]')

    circuit.input.update(A=bool(opts.a), B=bool(opts.b))
    generation = circuit.simulate().run_until(Y=True)
    print('Y gets no signal' if generation is None else f'Y gets a signal in the generation {generation}')
    print(render_entity(circuit, 'XorWires.rle'))
