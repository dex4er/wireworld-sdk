import sys
from functools import partial
from itertools import product

from wireworld import Circuit, Composite, Endpoint, Input, Output, choose
from wireworld.library import And, Cross, Lamp, Or, Xor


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
    """A + B. As an element, it is used like a gate, and each circuit takes the shape for its period."""

    A: Input
    B: Input
    Sum: Output
    Carry: Output

    shapes = [Composite(half_adder), Composite(partial(half_adder, period=4))]

    def logic(self) -> None:
        self.Sum = self.A != self.B
        self.Carry = self.A and self.B


def lamp(signal: Endpoint, rings: int = 1) -> Endpoint:
    """The same signal behind rings, which stay lit when it was 1."""
    ring = signal.circuit.add(Lamp(rings))
    signal >> ring.A
    return ring.Y


def full_adder(name: str, period: int | None = None, lamps: bool = False) -> Circuit:
    """A + B + CarryIn, as Sum and Carry, with lamps when it is not a part of something larger."""

    def show(signal: Endpoint) -> Endpoint:
        return lamp(signal) if lamps else signal

    circuit = Circuit(name, period=period)
    # In this order from the top, no wires have to cross outside of the half adders.
    carry_in, a, b = (circuit.add_input(pin) for pin in ('CarryIn', 'A', 'B'))
    first, second, either = circuit.add(HalfAdder), circuit.add(HalfAdder), circuit.add(Or)
    total, carry = circuit.add_output('Sum'), circuit.add_output('Carry')

    show(a) >> first.A
    show(b) >> first.B
    show(carry_in) >> second.A
    first.Sum >> second.B
    show(second.Sum) >> total
    # Never both of them: with a carry of the first one, its sum is 0.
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
    # The state at the start: 1 + 1 + 1.
    circuit.input.update(A=True, B=True, CarryIn=True)
    return circuit


circuits = [
    full_adder('FullAdder', lamps=True),
    # For signals each 4 generations it is made of other shapes of the same elements.
    full_adder('ClockedFullAdder', period=4, lamps=True),
]

if __name__ == '__main__':
    # Only the circuits named in the arguments, if there are any.
    circuits = choose(circuits, sys.argv[1:])
    for circuit in circuits:
        shape = circuit.element.variants[0]
        print(f'{circuit.name}, a result each {shape.period} generations:')
        for a, b, carry_in in product((False, True), repeat=3):
            circuit.input.update(A=a, B=b, CarryIn=carry_in)
            total, carry = (circuit.simulate().run(shape.delay[name])[name] for name in ('Sum', 'Carry'))
            print(f'  {a:d} + {b:d} + {carry_in:d} = {carry:d}{total:d}')
