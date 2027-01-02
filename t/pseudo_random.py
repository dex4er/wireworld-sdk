from itertools import groupby

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'sequential', 'pseudo-random', 'circuit.py')
TICK = 264
BITS = 4
# What the comments and the README of the example show.
NUMBERS = [0, 8, 12, 14, 7, 11, 13, 6, 3, 9, 4, 10, 5, 2, 1]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('example/sequential/pseudo-random/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Random'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    is_ok(len(shape.inputs), 0, 'no inputs')
    is_ok(circuit.loop, 180, 'the longest way in the loop')
    is_deeply_ok(sorted(NUMBERS), list(range(15)), 'each number but 15')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the first ticks in {name}')

    ticks = 3 * len(NUMBERS)
    delay = shape.delay['Q']
    simulation = circuit.simulate()
    simulation.run(delay + ticks * TICK)
    times = set(simulation.history['Q'])
    is_deeply_ok(
        [delay + tick * TICK in times for tick in range(ticks)],
        [bool(NUMBERS[tick % len(NUMBERS)] & 1) for tick in range(ticks)],
        'the lowest bit in the simulation',
    )

    # The lamps in the cells. Each one is lit when there is an electron in it, and all of them have to show the same
    # number for a while, or nobody could read it.
    left = shape.outputs['Q'].at[0] - circuit.pins['Q'].at[0]
    top = shape.outputs['Q'].at[1] - circuit.pins['Q'].at[1]
    rings: list[set[tuple[int, int]]] = []
    for part in circuit.parts:
        if part.name.startswith('Lamp'):
            x, y = part.at
            # Without the wire that comes to it, as signals of the bit are there before the lamp is lit.
            rings.append({(left + x + column, top + y + row) for column, row in part.variant.cells if column > 3})
    is_ok(len(rings), BITS, 'lamps')
    grid = shape.cells
    step = 6
    shown: list[int] = []
    for _ in range(0, ticks * TICK, step):
        heads = {point for point, state in grid.items() if state == HEAD}
        shown.append(sum(1 << (BITS - 1 - bit) for bit, ring in enumerate(rings) if heads & ring))
        grid = grid.run(step)
    # What lasts for shorter is a number that is changing.
    lasting = [(number, len(list(group)) * step) for number, group in groupby(shown)]
    steady = [number for number, time in lasting if time > TICK / 2]
    # The 0 at the start is over with the first tick, which comes at once.
    expected = [NUMBERS[tick % len(NUMBERS)] for tick in range(1, ticks)]
    is_deeply_ok(steady[: len(expected)], expected, 'each number is on the lamps most of the time')

draw = load_module(EXAMPLE.sibling('draw.py'))

with subtest('example/sequential/pseudo-random/draw.py'):
    for name in ('model', *engines):
        drawn = list(draw.draw([''] * 30, name))
        is_deeply_ok(sorted(drawn[:15]), list(range(15)), f'each number once in {name}')
        is_deeply_ok(drawn[15:], drawn[:15], 'and then the same again')
    unfair = [
        limit
        for limit in range(1, 16)
        for fair in [15 // limit * limit]
        for found in [list(draw.draw([str(limit)] * fair, 'model'))]
        if {found.count(number) for number in range(1, limit + 1)} != {fair // limit} or len(found) != fair
    ]
    is_deeply_ok(unfair, [], 'each number up to a limit comes as often as the others')

done_testing()
