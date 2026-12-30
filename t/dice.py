from itertools import groupby

from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld import HEAD
from wireworld.golly import find_bgolly
from wireworld.project import load_circuits
from wireworld.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'dice', 'circuit.py')
TICK = 360
# When the die rolls, and the faces in the order of rolling.
ROLLS = '000011101100101'
FACES = [2, 6, 4, 5, 3, 1]
# The dots of each face, in rows of the lamps.
PIPS = {1: '../.#./..', 2: '#./.../.#', 3: '#./.#./.#', 4: '##/.../##', 5: '##/.#./##', 6: '##/#.#/##'}

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('example/dice/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Dice'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    is_ok(len(shape.inputs), 0, 'no inputs')
    ok(0 < circuit.loop < TICK, 'the loops are faster than the clock')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the first ticks in {name}')

    # The lamps in the cells, in two rounds of the random bits.
    ticks = 2 * len(ROLLS)
    left = shape.outputs['C'].at[0] - circuit.pins['C'].at[0]
    top = shape.outputs['C'].at[1] - circuit.pins['C'].at[1]
    lamps: list[tuple[int, int, set[tuple[int, int]]]] = []
    for part in circuit.parts:
        if part.name.startswith('Lamp'):
            x, y = part.at
            # Without the wire that comes to it.
            lamps.append((y, x, {(left + x + column, top + y + row) for column, row in part.variant.cells if row > 3}))
    lamps.sort(key=lambda lamp: lamp[:2])
    is_ok(len(lamps), 7, 'lamps')
    step = 12
    grid = shape.cells
    seen: list[str] = []
    for _ in range(0, (ticks + 1) * TICK, step):
        heads = {point for point, state in grid.items() if state == HEAD}
        dots = ''.join('#' if heads & ring else '.' for _, _, ring in lamps)
        seen.append(f'{dots[:2]}/{dots[2:5]}/{dots[5:]}')
        grid = grid.run(step)
    # While the lamps change, they may look like another face for a moment.
    lasting = [(dots, len(list(group)) * step) for dots, group in groupby(seen)]
    steady = [dots for dots, time in lasting if dots in PIPS.values() and time > TICK / 4]
    count = (ROLLS * 2).count('1')
    is_deeply_ok(steady, [PIPS[FACES[number % 6]] for number in range(count + 1)], 'each face as a whole, for a while')
    resting = [time for dots, time in lasting if dots in PIPS.values() and time > 4 * TICK]
    is_ok(len(resting), 2, 'it lies for a longer time in each round')

done_testing()
