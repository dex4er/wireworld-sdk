from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld import HEAD, Entity
from wireworld.golly import find_bgolly
from wireworld.library import Memory
from wireworld.project import load_circuits, load_module
from wireworld.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'accumulator', 'circuit.py')
TICK = 108
PLACES = 5
ROUND = PLACES * TICK
# What the README of the example shows.
RESULTS = [number * 3 % 16 for number in range(17)]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('example/accumulator/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Accumulator'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    is_ok(circuit.loop, TICK, 'only the carry has to be in time')
    is_deeply_ok(load_module(EXAMPLE).results(circuit, len(RESULTS)), RESULTS, 'the simulation')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the first signals in {name}')

    # The port of Q, in the cells.
    x, y = shape.outputs['Q'].at
    delay = shape.delay['Q']
    grid = shape.cells.run(delay)
    seen: list[int] = []
    for _ in RESULTS:
        number = 0
        for bit in range(PLACES):
            number |= (grid.get((x, y)) == HEAD) << bit
            grid = grid.run(TICK)
        seen.append(number)
    is_deeply_ok(seen, RESULTS, 'the cells')
    start = shape.cells.run(ROUND)
    is_ok(start.run(16 * ROUND), start, 'and then it begins anew')

    # And the electrons in the loop, from the lowest bit at the top, as the README tells to look at them.
    left, top = (shape.outputs['Q'].at[axis] - circuit.pins['Q'].at[axis] for axis in (0, 1))
    memory = circuit.parts[0]
    x, y = memory.at
    loop = {(left + x + column, top + y + row): row for column, row in memory.variant.cells}
    # Where the bits of a number stand in the loop when the lowest one is on Q.
    entity = Entity(Memory(2**PLACES - 1, PLACES, TICK, tap=299, write=True)).element.variants[0].oriented('r180')
    exit_row = entity.outputs['Q'].at[1]
    column = sorted(row for (_, row), state in entity.cells.items() if state == HEAD and row != exit_row)
    seen = []
    for number in range(len(RESULTS)):
        grid = shape.cells.run(216 + number * ROUND)
        rows = {loop[point] for point, state in grid.items() if state == HEAD and point in loop}
        seen.append(sum(1 << bit for bit, row in enumerate(column) if row in rows))
    is_deeply_ok(seen, RESULTS, 'the electrons in the loop')

with subtest('Other numbers'):
    module = load_module(EXAMPLE)
    for step in (0, 1, 7, 8, 15):
        expected = [number * step % 16 for number in range(17)]
        is_deeply_ok(module.results(module.accumulator('Other', step), 17), expected, f'by {step}')

done_testing()
