from itertools import groupby

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits
from wirematrix.verify import ENGINES

EXAMPLE = curfile().dirname().sibling('example', 'device', 'kitt', 'circuit.py')
ROUND = 546
STEP = 2

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('example/device/kitt/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Kitt'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    for name, engine in engines.items():
        # There is no output to compare, so the cells of both engines are.
        is_ok(engine(shape.cells, ROUND + 100), shape.cells.run(ROUND + 100), f'the same cells in {name}')

    # The loop is the leftmost and the highest thing.
    x0, y0, _, _ = shape.cells.bounds()
    left, top = x0, y0
    lamps: list[tuple[int, set[tuple[int, int]]]] = []
    for part in circuit.parts:
        if part.name.startswith('Lamp'):
            x, y = part.at
            # Without the wire that comes to it, at the left or, in the last one, at the right.
            wire = part.variant.inputs['A'].at[0]
            rings = {(column, row) for column, row in part.variant.cells if abs(column - wire) > 2}
            lamps.append((x, {(left + x + column, top + y + row) for column, row in rings}))
    lamps.sort(key=lambda lamp: lamp[0])
    is_ok(len(lamps), 8, 'lamps')

    start = shape.cells.run(2 * ROUND)
    is_ok(start.run(ROUND), start, 'each round is the same')
    grid = start
    seen: list[list[bool]] = []
    # From the moment when the light is in the middle, and one round more, so that each light is there as a whole.
    for _ in range(0, 2 * ROUND, STEP):
        heads = {point for point, state in grid.items() if state == HEAD}
        seen.append([bool(heads & ring) for _, ring in lamps])
        grid = grid.run(STEP)
    lights: list[tuple[int, int, int]] = []
    for number in range(len(lamps)):
        time = 0
        for on, group in groupby(seen, lambda row, number=number: row[number]):
            length = len(list(group)) * STEP
            if on and 0 < time < ROUND + STEP:
                lights.append((time, number + 1, length))
            time += length
    lights.sort()
    order = [number for _, number, _ in lights][:14]
    first = order.index(1)
    is_deeply_ok(order[first:] + order[:first], [1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2], 'there and back')
    is_deeply_ok({length for _, _, length in lights}, {86}, 'each one is lit for the same time')
    ok(all(1 <= sum(row) <= 4 for row in seen), 'there is always light, on a few lamps')

done_testing()
