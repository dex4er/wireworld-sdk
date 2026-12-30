import sys
from itertools import product

from wireworld import Circuit, Endpoint, choose
from wireworld.library import And, Cross, Lamp, Xor


def lamp(signal: Endpoint) -> Endpoint:
    """The same signal behind a ring, which stays lit when it was 1."""
    ring = signal.circuit.add(Lamp)
    signal >> ring.A
    return ring.Y


def half_adder(name: str, period: int | None = None) -> Circuit:
    """A + B, as Sum and Carry."""
    circuit = Circuit(name, period=period)
    a, b = circuit.add_input('A'), circuit.add_input('B')
    cross, xor, both = circuit.add(Cross), circuit.add(Xor), circuit.add(And)
    total, carry = circuit.add_output('Sum'), circuit.add_output('Carry')

    # Both gates need both inputs, so one wire of A has to cross one of B.
    shown_a, shown_b = lamp(a), lamp(b)
    shown_a >> xor.A
    shown_a >> cross.A
    shown_b >> cross.B
    shown_b >> both.B
    cross.Z >> xor.B
    cross.Y >> both.A
    lamp(xor.Y) >> total
    lamp(both.Y) >> carry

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
    # The state at the start: 1 + 1.
    circuit.input.update(A=True, B=True)
    return circuit


circuits = [
    half_adder('HalfAdder'),
    # For signals each 4 generations it is made of other shapes of the same elements.
    half_adder('ClockedHalfAdder', period=4),
]

if __name__ == '__main__':
    # Only the circuits named in the arguments, if there are any.
    circuits = choose(circuits, sys.argv[1:])
    for circuit in circuits:
        shape = circuit.element.variants[0]
        print(f'{circuit.name}, a result each {shape.period} generations:')
        for a, b in product((False, True), repeat=2):
            circuit.input.update(A=a, B=b)
            total, carry = (circuit.simulate().run(shape.delay[name])[name] for name in ('Sum', 'Carry'))
            print(f'  {a:d} + {b:d} = {carry:d}{total:d}')
