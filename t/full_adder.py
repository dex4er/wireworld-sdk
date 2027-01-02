from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import Circuit, Period
from wirematrix.entity import Entity
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_subjects
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'basic', 'full-adder', 'circuit.py')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

subjects = load_subjects(str(EXAMPLE))
circuits = [subject for subject in subjects if isinstance(subject, Circuit)]
elements = [subject for subject in subjects if not isinstance(subject, Circuit)]

with subtest('The half adder is an element of the project'):
    is_deeply_ok([kind.__name__ for kind in elements], ['HalfAdder'], 'elements')
    for kind in elements:
        variants = Entity(kind).element.variants
        is_deeply_ok([variant.period for variant in variants], [Period(5), Period(4)], 'a shape for each period')
        for number in range(len(variants)):
            for engine in engines:
                check_entity(lambda: Entity(kind), number, ENGINES[engine])
                pass_ok(f'variant {number} in {engine}')

with subtest('The full adders'):
    is_deeply_ok([circuit.name for circuit in circuits], ['FullAdder', 'FastFullAdder'], 'circuits')
    periods = [circuit.element.variants[0].period for circuit in circuits]
    is_deeply_ok(periods, [Period(5), Period(4)], 'periods')
    for circuit in circuits:
        for a, b, c in product((False, True), repeat=3):
            circuit.input.update(A=a, B=b, CarryIn=c)
            circuit.logic()
            result = 2 * circuit.output['Carry'] + circuit.output['Sum']
            is_ok(result, a + b + c, f'{circuit.name}: {a:d} + {b:d} + {c:d}')
        for engine in engines:
            check_entity(lambda: circuit, engine=ENGINES[engine])
            pass_ok(f'{circuit.name} in {engine}')

with subtest('The full adders of NOR gates'):
    circuits = load_circuits(EXAMPLE.sibling('nor.py'))
    periods = [circuit.element.variants[0].period for circuit in circuits]
    is_deeply_ok(periods, [Period(6, 6), Period(4, 4)], 'periods')
    for circuit in circuits:
        for a, b, c in product((False, True), repeat=3):
            circuit.input.update(A=a, B=b, CarryIn=c)
            circuit.logic()
            result = 2 * circuit.output['Carry'] + circuit.output['Sum']
            is_ok(result, a + b + c, f'{circuit.name}: {a:d} + {b:d} + {c:d}')
        for engine in engines:
            check_entity(lambda: circuit, engine=ENGINES[engine])
            pass_ok(f'{circuit.name} in {engine}')

done_testing()
