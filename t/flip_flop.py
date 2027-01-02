from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import Circuit
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits
from wirematrix.verify import ENGINES, bench, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'sequential', 'flip-flop', 'circuit.py')

# What the README of the example shows.
OUTPUT = '..#####....####.....'

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def slots(circuit: Circuit, times: list[int]) -> str:
    """The signals on Q, one character for each slot of those that wait on the wires."""
    assert circuit.period
    first = circuit.element.variants[0].delay['Q'] - len(OUTPUT) * circuit.period
    return ''.join('#' if first + n * circuit.period in times else '.' for n in range(len(OUTPUT)))


with subtest('example/sequential/flip-flop/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['FlipFlopFor4', 'FlipFlopFor6'], 'circuits')
    is_deeply_ok([circuit.period for circuit in circuits], [4, 6], 'periods')
    for circuit in circuits:
        shape = circuit.element.variants[0]
        time = shape.delay['Q'] - 1
        simulation = circuit.simulate()
        simulation.run(time)
        is_ok(slots(circuit, simulation.history['Q']), OUTPUT, f'{circuit.name}: the simulation')
        for name, engine in engines.items():
            fired = bench(shape, [], 1, time, engine).fired
            is_deeply_ok(fired['Q'], simulation.history['Q'], f'{circuit.name}: the cells in {name}')
            check_entity(lambda: circuit, engine=engine)
            pass_ok(f'{circuit.name}: other signals in {name}')

done_testing()
