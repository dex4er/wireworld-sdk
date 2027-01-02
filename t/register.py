import random

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits
from wirematrix.verify import ENGINES, bench, verify_circuit

EXAMPLE = curfile().dirname().sibling('example', 'sequential', 'register', 'circuit.py')
PERIOD = 6
BITS = 4

# What the README of the example shows.
OUTPUT = '000005555555555555588888888888888000'

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def numbers(fired: dict[str, list[int]], first: int, count: int) -> list[int]:
    """The numbers on Q3 to Q0, from the generation of the first one."""
    return [sum(1 << bit for bit in range(BITS) if first + slot * PERIOD in fired[f'Q{bit}']) for slot in range(count)]


with subtest('example/sequential/register/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Register'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    is_ok(circuit.period, PERIOD, 'period')
    delay = shape.delay['Q0']
    is_deeply_ok([*shape.delay.values()], [delay] * BITS, 'all the bits leave together')

    first = delay - len(OUTPUT) * PERIOD
    simulation = circuit.simulate()
    simulation.run(delay - 1)
    is_ok(''.join(map(str, numbers(simulation.history, first, len(OUTPUT)))), OUTPUT, 'the simulation')

    # Numbers of all the bits, after those that wait on the wires.
    rng = random.Random(4)
    start = -(-delay // PERIOD) * PERIOD
    slots = [{'C': rng.random() < 0.3} | {f'D{bit}': rng.random() < 0.5 for bit in range(BITS)} for _ in range(100)]
    kept = int(OUTPUT[-1])
    expected: list[int] = []
    for slot in slots:
        expected.append(kept)
        if slot['C']:
            kept = sum(1 << bit for bit in range(BITS) if slot[f'D{bit}'])
    time = start + (len(slots) - 1) * PERIOD + delay
    for name, engine in engines.items():
        result = bench(shape, slots, PERIOD, time, engine, start)
        waiting = numbers(result.fired, first, len(OUTPUT))
        is_ok(''.join(map(str, waiting)), OUTPUT, f'the cells in {name}')
        is_deeply_ok(numbers(result.fired, start + delay, len(slots)), expected, f'other numbers in {name}')
        verify_circuit(circuit, PERIOD, engine)
        pass_ok(f'and the simulation agrees in {name}')

done_testing()
