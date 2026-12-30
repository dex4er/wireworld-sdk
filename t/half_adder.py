from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld import Period
from wireworld.golly import find_bgolly
from wireworld.project import load_circuits
from wireworld.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'half-adder', 'circuit.py')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('example/half-adder/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    names = [circuit.name for circuit in circuits]
    is_deeply_ok(names, ['HalfAdder', 'ClockedHalfAdder'], 'circuits')
    periods = [circuit.element.variants[0].period for circuit in circuits]
    is_deeply_ok(periods, [Period(5), Period(4, 4)], 'periods')
    for number, circuit in enumerate(circuits):
        for a, b in product((False, True), repeat=2):
            circuit.input.update(A=a, B=b)
            circuit.logic()
            is_ok(2 * circuit.output['Carry'] + circuit.output['Sum'], a + b, f'{circuit.name}: {a:d} + {b:d}')
        for engine in engines:
            check_entity(lambda: load_circuits(EXAMPLE)[number], engine=ENGINES[engine])
            pass_ok(f'{circuit.name} in {engine}')

done_testing()
