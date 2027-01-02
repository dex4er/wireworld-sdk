"""The comparator of two bits, drawn gate by gate as in the textbooks.

    A --+--> Not --+
        |          +--> And --+-------------> A < B    only B is 1
    B --|--+-------+          |
        |  |                  +--> Nor -----> A = B    neither of them
        |  +--> Not --+       |
        |             +--> And --+----------> A > B    only A is 1
        +-------------+

    A  B    A < B  A = B  A > B
    0  0      0      1      0
    0  1      1      0      0
    1  0      0      0      1
    1  1      0      1      0

A bit is greater than another one only when it is 1 and the other one is 0. So each of the two And has one of the bits as it is, and the other
one negated. When neither of them finds a difference, the bits are equal, and the Nor tells that. A Xnor would tell the same, but the Nor gets it
for one gate from what is there already.

Always exactly one of the outputs is 1. This makes it easy to see that something is broken: no lamp or two of them cannot happen in a circuit that works.

How it is built in WireWorld:

- One pair of wires has to cross. Each bit goes to both And, and the And have to reach the Nor and the outside, so it cannot be drawn flat. The crossing
  is the one in the middle of the picture, where each bit goes over to the gate of the other one.

- The Not gates are clocks that a signal stops, so they give an electron in each period when nothing comes. Without them "A = B" could not light for two
  zeros: nothing comes in then, and a wire without electrons cannot make one.

- An And with a Not before it is so common here that the library has one gate for both, the Nimply. It does the same with a few cells and without a clock. The comparator
  in four_bits.py is made with it.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import And, Cross, Lamp, Nor, Not

STEP = 6
ANSWERS = {'Less': 'A < B', 'Equal': 'A = B', 'Greater': 'A > B'}


def one_bit(name: str, a: bool = False, b: bool = False, lamps: bool = True) -> Circuit:
    """The comparator of two bits, with the state of its inputs."""
    circuit = Circuit(name, period=STEP)
    pin_a = circuit.add_input('A', at=(5, 12))
    pin_b = circuit.add_input('B', at=(5, 43))
    not_a = circuit.add(Not, at=(9, 3))
    not_b = circuit.add(Not, at=(11, 41))
    cross = circuit.add(Cross, at=(8, 21))
    less = circuit.add(And, at=(25, 2), orientation='r270')
    greater = circuit.add(And, at=(26, 39), orientation='r90')
    equal = circuit.add(Nor, at=(28, 19), orientation='r90')

    pin_a >> not_a.A
    pin_b >> not_b.A
    pin_a >> cross.A
    pin_b >> cross.B
    not_a.Y >> less.A
    cross.Z >> less.B
    cross.Y >> greater.A
    not_b.Y >> greater.B
    less.Y >> equal.A
    greater.Y >> equal.B

    # What shows the answer.
    for number, (place, gate) in enumerate({'Less': less, 'Equal': equal, 'Greater': greater}.items()):
        if lamps:
            lamp = circuit.add(Lamp(3), at=(58, -12 + 27 * number))
            gate.Y >> lamp.A
            lamp.Y >> circuit.add_output(place, at=(83, lamp.at[1] + 1))
            circuit.add_label(ANSWERS[place].replace(' ', ''), at=(43, lamp.at[1] + 10), of=lamp)
        else:
            gate.Y >> circuit.add_output(place, at=(37, (0, 29, 44)[number]))

    circuit.add_label('A', pin_a)
    circuit.add_label('B', pin_b)
    circuit.input['A'], circuit.input['B'] = a, b
    return circuit


def answer(circuit: Circuit) -> str:
    """What the outputs say, each read when its signal comes."""
    delay = circuit.element.variants[0].delay
    return ' and '.join(text for place, text in ANSWERS.items() if circuit.simulate().run(delay[place])[place])


circuit = one_bit('OneBit', a=True)

if __name__ == '__main__':
    opts = GetOpt().option('a=i').option('b=i').parse()
    if not opts or sys.argv[1:] or not all((bit or 0) in (0, 1) for bit in (opts.a, opts.b)):
        raise SystemExit('Usage: one_bit.py [-a <0 or 1>] [-b <0 or 1>]')
    pairs = [(0, 0), (0, 1), (1, 1), (1, 0)]
    if (opts.a, opts.b) != (None, None):
        pairs = [(opts.a or 0, opts.b or 0)]

    for a, b in pairs:
        circuit = one_bit('OneBit', bool(a), bool(b))
        print(f'A = {a}, B = {b}: {answer(circuit)}')
