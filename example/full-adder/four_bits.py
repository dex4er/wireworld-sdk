import sys
from functools import partial

from circuit import full_adder, lamp

from wireworld import Circuit, Composite, Input, Output, choose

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


def adder(name: str, period: int | None = None) -> Circuit:
    """A + B + CarryIn, with the bits A0, A1 and so on, as S0, S1 and so on, and Carry."""
    circuit = Circuit(name, period=period)
    carry_in = circuit.add_input('CarryIn')
    circuit.add_label('CIN', carry_in)
    carry = lamp(carry_in, RINGS)
    for bit in range(BITS):
        a, b = circuit.add_input(f'A{bit}'), circuit.add_input(f'B{bit}')
        one = circuit.add(FullAdder)
        total = circuit.add_output(f'S{bit}')
        # It leaves at the bottom and comes in at the top of the next one, so no wires cross.
        carry >> one.CarryIn
        lamp(a, RINGS) >> one.A
        lamp(b, RINGS) >> one.B
        lamp(one.Sum, RINGS) >> total
        carry = one.Carry
        for pin in (a, b, total):
            circuit.add_label(pin.name, pin)
    last = circuit.add_output('Carry')
    lamp(carry, RINGS) >> last
    circuit.add_label('CARRY', last)
    # The state at the start, where the carry goes through all the bits.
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


circuits = [adder('Adder'), adder('ClockedAdder', period=4)]

if __name__ == '__main__':
    # Only the circuits named in the arguments, if there are any.
    circuits = choose(circuits, sys.argv[1:])
    for circuit in circuits:
        print(f'{circuit.name}, a result each {circuit.element.variants[0].period} generations:')
        for a, b in ((0, 0), (5, 3), (9, 7), (15, 15), (15, 1)):
            put(circuit, a, b)
            print(f'  {a:2} + {b:2} = {result(circuit):2}')
