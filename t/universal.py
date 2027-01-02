from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import Circuit
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'basic', 'universal')
TABLES = {
    'Not': [True, False],
    'And': [False, False, False, True],
    'Or': [False, True, True, True],
    'Nand': [True, True, True, False],
    'Nor': [True, False, False, False],
    'Xor': [False, True, True, False],
    'Xnor': [True, False, False, True],
    'Imply': [True, True, False, True],
    'Nimply': [False, False, True, False],
}

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def table(circuit: Circuit) -> list[bool]:
    found: list[bool] = []
    for values in product((False, True), repeat=len(circuit.input)):
        circuit.input.update(zip(circuit.input, values, strict=True))
        circuit.logic()
        found.append(circuit.output['Y'])
    return found


for family, gates in (
    ('Nand', ['Not', 'And', 'Or', 'Nor', 'Xor', 'Xnor', 'Imply', 'Nimply']),
    ('Nor', ['Not', 'Or', 'And', 'Nand', 'Xnor', 'Xor', 'Nimply', 'Imply']),
    ('Mixed', ['And', 'Or']),
):
    with subtest(f'example/basic/universal/{family.lower()}.py'):
        script = EXAMPLE.child(f'{family.lower()}.py')
        circuits = load_circuits(script)
        is_deeply_ok([circuit.name for circuit in circuits], [family + gate for gate in gates], 'circuits')
        for number, gate in enumerate(gates):
            is_deeply_ok(table(circuits[number]), TABLES[gate], f'table of truth of {gate}')
            for engine in engines:
                check_entity(lambda: load_circuits(script)[number], engine=ENGINES[engine])
                pass_ok(f'{gate} in {engine}')

done_testing()
