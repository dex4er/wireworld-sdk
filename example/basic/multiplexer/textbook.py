"""The multiplexer of the textbooks: a gate for each input, and S opens one of them.

    A ---------------> And --+
                        ^    +--> Or --> Y
         +--> Not ------+    |
    S ---+                   |
         +------------> And -+
    B ------------------^

When S is 0, the Not makes a 1 of it, so the upper And lets A through, and the lower one is closed. When S is 1, it is the other way round. One
of the two is always closed, so the Or gets a signal from one side at most and only joins the two wires.

More inputs need only more gates in such a circuit, as in four_inputs.py.

How it is built in WireWorld:

- The Not is a clock that a signal stops, so electrons go around in it all the time, also when nothing comes in.

- S goes to two gates, and one of its ways is longer by the Not. The wires of A, of B and of S to the lower gate have to wait for it.

- S comes from between A and B. So two of these side by side with the same S need a crossing: its wire has to get from between one pair of data to between the
  other one. The Multiplexer of the library takes S from the outside, and this is why the four inputs in circuit.py need none.

The Multiplexer of the library does the same with another set of gates, without the Not. compare.py puts them side by side.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import And, Not, Or

# The places for signals 6 generations apart, and for the ones 4 generations apart, whose gates have other shapes.
PLACES = {
    6: {'A': (0, 0), 'S': (0, 3), 'B': (0, 14), 'Y': (23, 18)},
    4: {'A': (0, 1), 'S': (0, 12), 'B': (0, 17), 'Y': (23, 11)},
}


def textbook(
    name: str, period: int = 6, a: bool = False, b: bool = False, s: bool = False, labels: bool = True
) -> Circuit:
    """The multiplexer of two And, with the state of its inputs."""
    circuit = Circuit(name, period=period)
    pin = PLACES[period]
    pin_a = circuit.add_input('A', at=pin['A'])
    pin_s = circuit.add_input('S', at=pin['S'])
    pin_b = circuit.add_input('B', at=pin['B'])
    if period == 6:
        closed = circuit.add(Not, at=(6, 4), orientation='r90')
        first = circuit.add(And, at=(13, 5))
        second = circuit.add(And, at=(0, 9))
        either = circuit.add(Or, at=(20, 13), orientation='r90')
    else:
        closed = circuit.add(Not, at=(1, 4), orientation='m180')
        first = circuit.add(And, at=(8, 0), variant=2)
        second = circuit.add(And, at=(6, 9), variant=2)
        either = circuit.add(Or, at=(19, 10))

    pin_a >> first.A
    pin_s >> closed.A
    closed.Y >> first.B
    pin_s >> second.A
    pin_b >> second.B
    first.Y >> either.A
    second.Y >> either.B
    either.Y >> circuit.add_output('Y', at=pin['Y'])

    for name in 'ASBY' if labels else '':
        circuit.add_label(name, circuit.pins[name])
    circuit.input.update(A=a, B=b, S=s)
    return circuit


circuit = textbook('Textbook', a=True)

if __name__ == '__main__':
    opts = GetOpt().option('a=i').option('b=i').option('s=i').parse()
    if not opts or sys.argv[1:] or not all((bit or 0) in (0, 1) for bit in (opts.a, opts.b, opts.s)):
        raise SystemExit('Usage: textbook.py [-a <0 or 1>] [-b <0 or 1>] [-s <0 or 1>]')
    rows = [(s, a, b) for s in (0, 1) for a in (0, 1) for b in (0, 1)]
    if (opts.a, opts.b, opts.s) != (None, None, None):
        rows = [(opts.s or 0, opts.a or 0, opts.b or 0)]

    for s, a, b in rows:
        circuit = textbook('Textbook', a=bool(a), b=bool(b), s=bool(s))
        y = circuit.simulate().run(circuit.element.variants[0].delay['Y'])['Y']
        print(f'S = {s}, A = {a}, B = {b}: {y:d}')
