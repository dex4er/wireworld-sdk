"""An adder of two numbers of 4 bits, from 0 to 15.

It is the addition on paper: one full adder for each digit, from the lowest one, and the carry of each goes to the
next. The last carry is the fifth bit of the result, as 15 + 15 is 30. In a processor that has only 4 bits for a
number, this carry is the overflow.

It is called a ripple-carry adder, as the carry goes through it like a wave, and that is its weakness. The last digit
is not known until the carries of all the others are, so each further bit adds to the time. 15 + 1 shows it best:
there the carry is born in the lowest digit and goes through all of them. Fast processors have additional gates that
calculate the carries ahead (carry-lookahead), as the one in lookahead.py.

How it is built in WireWorld:

- A carry leaves at the bottom of an adder and comes in at the top of the next one, below it. So no wires cross
  between the digits, however many there are.

- The digits of the result do not leave together. S0 is the first one, and each next one is later by the way of the
  carry. In electronics the time depends on the numbers. Here it does not, as the way is always the same: a carry of 0
  is the place where an electron would be.

- A new addition can start every 5 generations, although a result of the small adder takes about a thousand. All those
  that have started are on their way at the same time, one behind the other, as on a production line. In processors it
  is called a pipeline.
"""

import sys
from functools import partial

from circuit import alarm, full_adder
from Pyjo.GetOpt import GetOpt

from wireworld import Circuit, Composite, Endpoint, Input, Output, choose

BITS = 4
# The circuit is large, and so are its lamps.
RINGS = 3


class FullAdder:
    """A + B + CarryIn, as Sum and Carry."""

    A: Input
    B: Input
    CarryIn: Input
    Sum: Output
    Carry: Output

    shapes = [Composite(partial(full_adder, 'FullAdder', period=period)) for period in (None, 4)]

    def logic(self) -> None:
        total = self.A + self.B + self.CarryIn
        self.Sum = total % 2 == 1
        self.Carry = total >= 2


def adder(name: str, period: int | None = None, lamps: bool = True) -> Circuit:
    """A + B + CarryIn, with the bits A0, A1 and so on, as S0, S1 and so on, and Carry."""

    def show(signal: Endpoint) -> Endpoint:
        return alarm(signal, RINGS) if lamps else signal

    circuit = Circuit(name, period=period)
    carry_in = circuit.add_input('CarryIn')
    carry = show(carry_in)

    for bit in range(BITS):
        a, b = circuit.add_input(f'A{bit}'), circuit.add_input(f'B{bit}')
        one = circuit.add(FullAdder)
        total = circuit.add_output(f'S{bit}')

        carry >> one.CarryIn
        show(a) >> one.A
        show(b) >> one.B
        show(one.Sum) >> total
        carry = one.Carry

        for pin in (a, b, total):
            circuit.add_label(pin.name, pin)

    last = circuit.add_output('Carry')
    show(carry) >> last

    circuit.add_label('CIN', carry_in)
    circuit.add_label('CARRY', last)

    # Here the carry goes through all the bits.
    put(circuit, 15, 1)
    return circuit


def put(circuit: Circuit, a: int, b: int) -> None:
    """Set the inputs to two numbers."""
    circuit.input['CarryIn'] = False
    for bit in range(BITS):
        circuit.input[f'A{bit}'] = bool(a >> bit & 1)
        circuit.input[f'B{bit}'] = bool(b >> bit & 1)


def result(circuit: Circuit) -> int:
    """The number on the outputs, each read when its signal comes."""
    delay = circuit.element.variants[0].delay
    outputs = [*(f'S{bit}' for bit in range(BITS)), 'Carry']
    return sum(circuit.simulate().run(delay[name])[name] << bit for bit, name in enumerate(outputs))


def answer(script: str, circuits: list[Circuit]) -> list[Circuit]:
    """Print the results of the circuits that are named, for the numbers of the options or for a few of them."""
    opts = GetOpt().option('a=i').option('b=i').parse()
    if not opts or not all(0 <= (number or 0) < 2**BITS for number in (opts.a, opts.b)):
        raise SystemExit(f'Usage: {script} [-a <0 to {2**BITS - 1}>] [-b <0 to {2**BITS - 1}>] [circuit...]')
    sums = [(0, 0), (5, 3), (9, 7), (15, 15), (15, 1)]
    if (opts.a, opts.b) != (None, None):
        sums = [(opts.a or 0, opts.b or 0)]

    circuits = choose(circuits, sys.argv[1:])
    for circuit in circuits:
        print(f'{circuit.name}, a result each {circuit.element.variants[0].period} generations:')
        for a, b in sums:
            put(circuit, a, b)
            print(f'  {a:2} + {b:2} = {result(circuit):2}')
    return circuits


circuits = [adder('Adder'), adder('ClockedAdder', period=4)]

if __name__ == '__main__':
    circuits = answer('four_bits.py', circuits)
