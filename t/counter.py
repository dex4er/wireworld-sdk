from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'sequential', 'counter', 'circuit.py')
TICK = 264
# All the numbers, and some of the next round.
TICKS = 260

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('example/sequential/counter/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Counter'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    is_ok(len(shape.inputs), 0, 'no inputs')
    is_deeply_ok(sorted(shape.outputs), [f'Q{bit}' for bit in range(8)], 'outputs')
    ok(shape.delay['Q7'] - shape.delay['Q0'] < TICK, 'a number is complete before the next one begins')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the first ticks in {name}')

    expected = [tick % 256 for tick in range(TICKS)]
    simulation = circuit.simulate()
    simulation.run(TICKS * TICK + shape.delay['Q7'])
    lit = {name: set(times) for name, times in simulation.history.items()}
    numbers = [
        sum(1 << bit for bit in range(8) if tick * TICK + shape.delay[f'Q{bit}'] in lit[f'Q{bit}'])
        for tick in range(TICKS)
    ]
    is_deeply_ok(numbers, expected, 'it counts to 255 and starts anew in the simulation')

    # The cells, with each digit read when its signal comes.
    grid = shape.cells
    time = 0
    numbers = [0] * TICKS
    events = sorted((tick * TICK + shape.delay[f'Q{bit}'], tick, bit) for tick in range(TICKS) for bit in range(8))
    for when, tick, bit in events:
        grid = grid.run(when - time)
        time = when
        if grid[shape.outputs[f'Q{bit}'].at] == HEAD:
            numbers[tick] |= 1 << bit
    is_deeply_ok(numbers, expected, 'and in the cells')

done_testing()
