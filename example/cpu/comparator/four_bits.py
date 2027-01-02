"""A comparator of two numbers of 4 bits, from 0 to 15, that come with all their bits at once.

    A0 B0         A1 B1         A2 B2         A3 B3
     |  |          |  |          |  |          |  |
    +-----+  G   +------+  G   +------+  G   +------+--+-----------> A > B
    |first|----->| link |----->| link |----->| link |  +--> Nor ---> A < B
    +-----+  E   +------+  E   +------+  E   +------+--+-----------> A = B

It is a chain with a link for each bit, from the lowest one. A link gets the answer about all the bits below it, "greater" and "equal", and makes the
one with its own bit in it:

- When A and B are the same here, the answer from below is still right, and it goes on.

- When they differ, this bit is worth more than all the ones below together, so what they said does not matter. The new answer is "greater" when the 1 is
  in A, and it is never "equal".

The SerialComparator of the library does exactly the same with each pair of bits. It has only one such link, and flip-flops that keep its answer until the next pair comes.
So the same work can be done in space, with more gates, or in time, with more ticks. This choice comes back in all of electronics: an adder has it too.

The chips for this, as the 7485, compare 4 bits as well and have inputs for the answer of the chip before, so they make longer chains. Inside they do not wait for the
bits one after another, but have large gates that look at all of them, as an adder with carry-lookahead does.

How it is built in WireWorld:

- A link is made of six elements, and none of them is a clock. "A and B differ" is a Xor. With this signal, a Nimply finds "they differ, and not B", which can be
  only A, and two others hold back the old answers.

- One crossing for each link is enough. The signal "they differ" has to reach both answers from below, so it crosses the upper one of them. Without a crossing
  the two answers could not come in at one side and leave at the other one, and the links would not fit in a row.

- The first link has nothing below it. It is smaller, without a crossing, and has a Not that makes "equal" from "they differ". For two zeros no signal comes
  in, and something has to make the electron that says "equal". Such a gate is a clock that a signal stops, as the Nor at the end is too.

- The higher bits have to wait until the answer from below is there. This is what the loops at the top are for: the wires of A3 and B3 are longer by the way
  through all the links before. In electronics they would just stay on their wires.

- A new pair of numbers can come every 6 generations, although an answer takes more than 300. All the pairs are on their way at the same time, each in another link.
"""

import sys
from functools import partial

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Composite, Input, Output
from wirematrix.library import Cross, Lamp, Nimply, Nor, Not, Or, Xor

A, B = 11, 12
BITS = 4
STEP = 6
# The distance between two links.
WIDTH = 35
ANSWERS = {'Greater': 'A > B', 'Less': 'A < B', 'Equal': 'A = B'}


def link(name: str) -> Circuit:
    """The answer for the bits below, G and E, with one more bit of both numbers."""
    circuit = Circuit(name, period=STEP)
    a = circuit.add_input('A', at=(3, 0), facing='N')
    b = circuit.add_input('B', at=(18, 0), facing='N')
    old_greater = circuit.add_input('G', at=(0, 20))
    old_equal = circuit.add_input('E', at=(0, 29))
    differ = circuit.add(Xor, at=(6, 3), orientation='m180')
    only_a = circuit.add(Nimply, at=(21, 9), orientation='m90')
    cross = circuit.add(Cross, at=(3, 13), orientation='m270')
    kept = circuit.add(Nimply, at=(16, 25), orientation='m270')
    greater = circuit.add(Or, at=(22, 25))
    equal = circuit.add(Nimply, at=(20, 32), orientation='m90')

    a >> differ.A
    b >> differ.B
    differ.Y >> only_a.A
    b >> only_a.B
    old_greater >> cross.A
    differ.Y >> cross.B
    cross.Y >> kept.A
    differ.Y >> kept.B
    old_equal >> equal.A
    cross.Z >> equal.B
    only_a.Y >> greater.A
    kept.Y >> greater.B
    greater.Y >> circuit.add_output('Greater', at=(31, 30))
    equal.Y >> circuit.add_output('Equal', at=(31, 36))
    return circuit


class Link:
    """Compares one more bit. G and E are the answer for the ones below it."""

    A: Input
    B: Input
    G: Input
    E: Input
    Greater: Output
    Equal: Output

    shapes = [Composite(partial(link, 'Link'))]

    def logic(self) -> None:
        self.Greater = self.G if self.A == self.B else self.A
        self.Equal = self.E and self.A == self.B


def comparator(name: str, a: int = 0, b: int = 0, bits: int = BITS, lamps: bool = True) -> Circuit:
    """The chain for numbers of 2 to 4 bits, with the numbers on its inputs."""
    circuit = Circuit(name, period=STEP)
    a0 = circuit.add_input('A0', at=(1, -28), facing='N')
    b0 = circuit.add_input('B0', at=(19, -28), facing='N')
    differ = circuit.add(Xor, at=(1, -9), orientation='m0')
    only_a = circuit.add(Nimply, at=(22, 3), orientation='m90')
    same = circuit.add(Not, at=(24, 21))

    a0 >> differ.A
    b0 >> differ.B
    differ.Y >> only_a.A
    b0 >> only_a.B
    differ.Y >> same.A
    greater, equal = only_a.Y, same.Y

    for bit in range(1, bits):
        higher = circuit.add(Link, at=(WIDTH * bit, 0))
        greater >> higher.G
        equal >> higher.E
        circuit.add_input(f'A{bit}', at=(WIDTH * bit + 3, -28), facing='N') >> higher.A
        circuit.add_input(f'B{bit}', at=(WIDTH * bit + 18, -28), facing='N') >> higher.B
        greater, equal = higher.Greater, higher.Equal

    end = WIDTH * bits - 4
    less = circuit.add(Nor, at=(end + 17, 25), orientation='r90')
    greater >> less.A
    equal >> less.B

    # What shows the answer.
    for number, (place, signal) in enumerate({'Greater': greater, 'Less': less.Y, 'Equal': equal}.items()):
        if lamps:
            lamp = circuit.add(Lamp(3), at=(end + 36, -12 + 27 * number))
            signal >> lamp.A
            lamp.Y >> circuit.add_output(place, at=(end + 61, lamp.at[1] + 1))
            circuit.add_label(ANSWERS[place].replace(' ', ''), lamp)
        else:
            signal >> circuit.add_output(place, at=(end + 27, (18, 32, 35)[number]))

    for name, pin in circuit.pins.items():
        if name[0] in 'AB':
            circuit.add_label(name, pin)
    put(circuit, a, b, bits)
    return circuit


def put(circuit: Circuit, a: int, b: int, bits: int = BITS) -> None:
    """Set the inputs to two numbers."""
    for bit in range(bits):
        circuit.input[f'A{bit}'] = bool(a >> bit & 1)
        circuit.input[f'B{bit}'] = bool(b >> bit & 1)


def answer(circuit: Circuit) -> str:
    """What the outputs say, each read when its signal comes."""
    delay = circuit.element.variants[0].delay
    return ' and '.join(text for place, text in ANSWERS.items() if circuit.simulate().run(delay[place])[place])


circuits = [link('Link'), comparator('FourBits', A, B)]

if __name__ == '__main__':
    opts = GetOpt().option('a=i').option('b=i').parse()
    if not opts or sys.argv[1:] or not all(0 <= (number or 0) < 2**BITS for number in (opts.a, opts.b)):
        raise SystemExit(f'Usage: four_bits.py [-a <0 to {2**BITS - 1}>] [-b <0 to {2**BITS - 1}>]')
    pairs = [(8, 7), (5, 5), (0, 0), (A, B)]
    if (opts.a, opts.b) != (None, None):
        pairs = [(opts.a or 0, opts.b or 0)]

    for a, b in pairs:
        put(circuits[1], a, b)
        print(f'A = {a:2}, B = {b:2}: {answer(circuits[1])}')
