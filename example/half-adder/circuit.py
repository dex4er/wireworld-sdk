from itertools import product

from wireworld import Circuit
from wireworld.library import And, Cross, Xor


def half_adder(name: str, period: int | None = None) -> Circuit:
    """A + B, as Sum and Carry."""
    circuit = Circuit(name, period=period)
    a, b = circuit.add_input('A'), circuit.add_input('B')
    cross, xor, both = circuit.add(Cross), circuit.add(Xor), circuit.add(And)
    total, carry = circuit.add_output('Sum'), circuit.add_output('Carry')

    # Both gates need both inputs, so one wire of A has to cross one of B.
    a >> xor.A
    a >> cross.A
    b >> cross.B
    b >> both.B
    cross.Z >> xor.B
    cross.Y >> both.A
    xor.Y >> total
    both.Y >> carry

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
    return circuit


small = half_adder('HalfAdder')
# For signals each 4 generations it is made of other shapes of the same elements.
clocked = half_adder('ClockedHalfAdder', period=4)

# The state at the start: 1 + 1.
for circuit in (small, clocked):
    circuit.input.update(A=True, B=True)

if __name__ == '__main__':
    for circuit in (small, clocked):
        shape = circuit.element.variants[0]
        print(f'{circuit.name}, a result each {shape.period} generations:')
        for a, b in product((False, True), repeat=2):
            circuit.input.update(A=a, B=b)
            total, carry = (circuit.simulate().run(shape.delay[name])[name] for name in ('Sum', 'Carry'))
            print(f'  {a:d} + {b:d} = {carry:d}{total:d}')
