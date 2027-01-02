from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Period
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits
from wirematrix.render import draw
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'basic', 'half-adder', 'circuit.py')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def lit(circuit: Circuit) -> int:
    """How many lamps are lit at the end, when no other electrons are left."""
    signals = [name for name, on in circuit.input.items() if on]
    after = draw(circuit.element.variants[0], signals).run(400)
    left = {point for point, state in after.items() if state == HEAD}
    lamps = 0
    while left:
        lamps += 1
        front = {left.pop()}
        while front:
            front = {p for p in left if any(max(abs(p[0] - q[0]), abs(p[1] - q[1])) < 3 for q in front)}
            left -= front
    return lamps


with subtest('example/basic/half-adder/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    names = [circuit.name for circuit in circuits]
    is_deeply_ok(names, ['HalfAdder', 'HalfAdderFor4'], 'circuits')
    periods = [circuit.element.variants[0].period for circuit in circuits]
    is_deeply_ok(periods, [Period(5), Period(4)], 'periods')
    for number, circuit in enumerate(circuits):
        for a, b in product((False, True), repeat=2):
            circuit.input.update(A=a, B=b)
            circuit.logic()
            is_ok(2 * circuit.output['Carry'] + circuit.output['Sum'], a + b, f'{circuit.name}: {a:d} + {b:d}')
        for engine in engines:
            check_entity(lambda: load_circuits(EXAMPLE)[number], engine=ENGINES[engine])
            pass_ok(f'{circuit.name} in {engine}')

with subtest('The lamps'):
    circuit = load_circuits(EXAMPLE)[0]
    for a, b in product((False, True), repeat=2):
        circuit.input.update(A=a, B=b)
        circuit.logic()
        is_ok(lit(circuit), a + b + sum(circuit.output.values()), f'{a:d} + {b:d}')

done_testing()
