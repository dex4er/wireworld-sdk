from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'accumulator', 'circuit.py')
BIT = 6
PLACES = 16
ROUND = PLACES * BIT
# What the README of the example shows.
RESULTS = [number * 3 % 16 for number in range(17)]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('example/cpu/accumulator/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Accumulator'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    is_deeply_ok(load_module(EXAMPLE).results(circuit, len(RESULTS)), RESULTS, 'the simulation')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the first signals in {name}')

    # The port of Q, in the cells.
    x, y = shape.outputs['Q'].at
    grid = shape.cells.run(shape.delay['Q'])
    seen: list[int] = []
    for _ in RESULTS:
        number = 0
        for bit in range(PLACES):
            number |= (grid.get((x, y)) == HEAD) << bit
            grid = grid.run(BIT)
        seen.append(number)
    is_deeply_ok(seen, RESULTS, 'the cells')
    start = shape.cells.run(ROUND)
    is_ok(start.run(16 * ROUND), start, 'and then it begins anew')

    # And the electrons in the second row of the loop, as the README tells to look at them.
    left, top = (shape.outputs['Q'].at[axis] - circuit.pins['Q'].at[axis] for axis in (0, 1))
    memory = circuit.parts[0]
    x, y = memory.at
    rows = sorted({row for _, row in memory.variant.cells if sum(cell[1] == row for cell in memory.variant.cells) > 12})
    row = top + y + rows[1]
    width = memory.variant.width
    seen = []
    for number in range(len(RESULTS)):
        grid = shape.cells.run(60 + number * ROUND)
        # Without the gates at the right side.
        heads = [left + x + column for column in range(width - 11) if grid.get((left + x + column, row)) == HEAD]
        # The lowest bit is in the last place of the row.
        seen.append(sum(1 << (left + x + 25 - head) // BIT for head in heads))
    is_deeply_ok(seen, RESULTS, 'the electrons in the loop')

with subtest('Other numbers'):
    module = load_module(EXAMPLE)
    for step, bits in ((0, 4), (1, 4), (7, 4), (8, 4), (15, 4), (1, 1), (77, 8), (12345, 15), (32767, 15)):
        circuit = module.accumulator('Other', step, bits)
        expected = [number * step % 2**bits for number in range(20)]
        is_deeply_ok(module.results(circuit, 20), expected, f'by {step} with {bits} bits')
        check_entity(lambda circuit=circuit: circuit, engine=engines.get('bgolly', ENGINES['wireworld']))
        pass_ok('and the cells')

done_testing()
