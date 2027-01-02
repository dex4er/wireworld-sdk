from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import Period
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits
from wirematrix.verify import ENGINES, verify_circuit

EXAMPLE = curfile().dirname().sibling('example', 'basic', 'full-adder', 'four_bits.py')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

circuits = load_circuits(EXAMPLE)
is_deeply_ok([circuit.name for circuit in circuits], ['Adder', 'FastAdder'], 'circuits')

for circuit, expected in zip(circuits, (Period(5), Period(4)), strict=True):
    with subtest(circuit.name):
        period = circuit.element.variants[0].period
        is_deeply_ok(period, expected, 'period')
        wrong: list[tuple[int, int, bool]] = []
        for a, b, carry in product(range(16), range(16), (False, True)):
            circuit.input['CarryIn'] = carry
            for bit in range(4):
                circuit.input[f'A{bit}'] = bool(a >> bit & 1)
                circuit.input[f'B{bit}'] = bool(b >> bit & 1)
            circuit.logic()
            outputs = [circuit.output[name] for name in ('S0', 'S1', 'S2', 'S3', 'Carry')]
            if sum(on << bit for bit, on in enumerate(outputs)) != a + b + carry:
                wrong.append((a, b, carry))
        is_deeply_ok(wrong, [], 'all the sums')
        # Only with the shortest period, as the pictures for longer ones are large.
        for name, engine in engines.items():
            verify_circuit(circuit, expected.least, engine)
            pass_ok(f'cells in {name}')

done_testing()
