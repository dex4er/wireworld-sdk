"""Four inputs, in two ways: with a gate for each of them, as in the textbooks, and with three multiplexers of two inputs.

    With gates:                                As a tree:

    D3 -- S1,     S0 --> And --+               D0 --> 0 +-----+
    D2 -- S1, not S0 --> And --+--> Or --> Y   D1 --> 1 | MUX |--> 0 +-----+
    D1 -- not S1, S0 --> And --+                        +--S0-+      | MUX |--> Y
    D0 -- not S1,                              D2 --> 0 +-----+      |     |
          not S0 ------> And --+               D3 --> 1 | MUX |--> 1 +--S1-+
                                                        +--S0-+

    S1  S0    Y
    0   0     D0
    0   1     D1
    1   0     D2
    1   1     D3

The one with gates asks each input: is it your number? Exactly one of the four And is open. This part is a decoder of an address, and memories have it too.
The tree asks for one bit of the number at a time: S0 leaves two of the four inputs, and S1 one of these.

In silicon the first one is quick, as a signal goes through three gates only, however many inputs there are, but the And get more and more inputs. The tree is
small. Large multiplexers are made of both.

How it is built in WireWorld:

- An And of three inputs is two And one after the other, as the gates have two inputs here. So the inputs meet S0 first, and then S1.

- S0 and S1 have to reach four wires that lie side by side, and this is not possible without crossing some of them. But a signal that crosses a wire and also decides whether
  the wire is open needs only one element for both, the CrossAnd. There are four of them, and a single Cross, where S1 goes over a branch of S0.

- The textbooks have two Not. Here S1 has one for D0 and another one for D1, since a Not is much smaller than one more crossing.

- The tree has no crossing at all. S0 goes between the two multiplexers at the left, and the upper one is upside down. It has a quarter of the cells, and the answer comes
  three times as fast: in WireWorld the time goes by in the wires, and small circuits have short ones.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import And, Cross, CrossAnd, Multiplexer, Not, Or

STEP = 6
DATA = 0b0110


def gates(name: str, number: int = 0, data: int = DATA, labels: bool = True) -> Circuit:
    """An And for each input, with a number from 0 to 3 on S1 and S0, and with the bits of the data on D3 to D0."""
    circuit = Circuit(name, period=STEP)
    d1 = circuit.add_input('D1', at=(0, 0))
    d3 = circuit.add_input('D3', at=(0, 16))
    s0 = circuit.add_input('S0', at=(0, 19))
    s1 = circuit.add_input('S1', at=(0, 26))
    d2 = circuit.add_input('D2', at=(0, 38))
    d0 = circuit.add_input('D0', at=(0, 43))

    # The ones for S0.
    cross = circuit.add(Cross, at=(6, 25))
    not_s0 = circuit.add(Not, at=(25, 29), orientation='r90')
    three = circuit.add(CrossAnd, at=(8, 7), orientation='r270')
    one = circuit.add(And, at=(31, 2))
    two = circuit.add(CrossAnd, at=(20, 36), orientation='m270')
    zero = circuit.add(And, at=(23, 52))

    s0 >> cross.A
    s0 >> three.A
    s1 >> cross.B
    cross.Y >> not_s0.A
    d3 >> three.B
    three.Z >> one.B
    d1 >> one.A
    not_s0.Y >> two.A
    d2 >> two.B
    two.Z >> zero.A
    d0 >> zero.B

    # The ones for S1.
    last_three = circuit.add(CrossAnd, at=(31, 13), orientation='r270')
    not_for_one = circuit.add(Not, at=(45, 6), orientation='m180')
    last_one = circuit.add(And, at=(52, 13))
    last_two = circuit.add(CrossAnd, at=(43, 38), orientation='m90')
    not_for_zero = circuit.add(Not, at=(56, 39), orientation='r90')
    last_zero = circuit.add(And, at=(60, 46))

    cross.Z >> last_three.A
    cross.Z >> last_two.A
    three.Y >> last_three.B
    last_three.Z >> not_for_one.A
    not_for_one.Y >> last_one.B
    one.Y >> last_one.A
    two.Y >> last_two.B
    last_two.Z >> not_for_zero.A
    not_for_zero.Y >> last_zero.A
    zero.Y >> last_zero.B

    # Only one of the four has a signal, and it goes on.
    upper = circuit.add(Or, at=(65, 4))
    lower = circuit.add(Or, at=(66, 43))
    either = circuit.add(Or, at=(65, 35))

    last_one.Y >> upper.A
    last_three.Y >> upper.B
    last_two.Y >> lower.A
    last_zero.Y >> lower.B
    upper.Y >> either.A
    lower.Y >> either.B
    end = circuit.add_output('Y', at=(71, 34))
    either.Y >> end

    put(circuit, number, data, labels)
    if labels:
        circuit.add_label('Y', (66, 27), of=end)
    return circuit


def tree(name: str, number: int = 0, data: int = DATA, labels: bool = True) -> Circuit:
    """The same with three multiplexers."""
    circuit = Circuit(name, period=STEP)
    d1 = circuit.add_input('D1', at=(0, 7))
    d0 = circuit.add_input('D0', at=(0, 13))
    s0 = circuit.add_input('S0', at=(0, 16))
    d2 = circuit.add_input('D2', at=(0, 21))
    d3 = circuit.add_input('D3', at=(0, 30))
    s1 = circuit.add_input('S1', at=(24, 0), facing='N')
    low = circuit.add(Multiplexer, at=(3, 0), orientation='m180')
    high = circuit.add(Multiplexer, at=(6, 21))
    last = circuit.add(Multiplexer, at=(18, 11))

    d0 >> low.A
    d1 >> low.B
    s0 >> low.S
    d2 >> high.A
    d3 >> high.B
    s0 >> high.S
    low.Y >> last.A
    high.Y >> last.B
    s1 >> last.S
    end = circuit.add_output('Y', at=(34, 18))
    last.Y >> end

    put(circuit, number, data, labels)
    if labels:
        circuit.add_label('Y', end)
    return circuit


def put(circuit: Circuit, number: int, data: int, labels: bool = False) -> None:
    """Set the inputs, and write their names beside them."""
    for name in circuit.input:
        circuit.input[name] = bool((number if name[0] == 'S' else data) >> int(name[1]) & 1)
        if labels:
            circuit.add_label(name, circuit.pins[name])


def answer(circuit: Circuit) -> bool:
    return circuit.simulate().run(circuit.element.variants[0].delay['Y'])['Y']


circuits = [gates('Gates'), tree('Tree')]

if __name__ == '__main__':
    opts = GetOpt().option('d=i', default=DATA).option('s=i').parse()
    if not opts or sys.argv[1:] or not 0 <= opts.d <= 15 or (opts.s or 0) not in range(4):
        raise SystemExit('Usage: four_inputs.py [-d <0 to 15>] [-s <0 to 3>]')
    numbers = [3, 2, 1, 0] if opts.s is None else [opts.s]

    print(f'D3 to D0 are {opts.d:04b}')
    for number in numbers:
        for circuit in circuits:
            put(circuit, number, opts.d)
        print(f'S = {number}: ' + ', '.join(f'{circuit.name} {answer(circuit):d}' for circuit in circuits))
