import random

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'mov')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE.child('circuit.py'))

with subtest('The cells'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('circuit.py'))], ['Mov'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the same as the model in {name}')
    # A takes its first number anew and B keeps its last one, so the animation has no jump.
    grid = module.circuit.element.variants[0].cells.run(module.ROUND)
    ok(grid.run(module.ROUND) == grid, 'a round ends as it has begun')
    ok(grid.run(module.ROUND // 2) != grid, 'and not earlier')

with subtest('The numbers'):
    is_deeply_ok(module.results(module.circuit), [0, 5, 5, 5, 3, 3, 10, 10], 'the default')
    chance = random.Random(1)
    for _ in range(5):
        orders: list[tuple[str, int | None]] = []
        wanted: list[int] = []
        a = b = 0
        for _ in range(module.ORDERS):
            if chance.random() < 0.5:
                a = chance.randrange(1 << module.BITS)
                orders.append(('A', a))
            else:
                b = a
                orders.append(('B', None))
            wanted.append(b)
        is_deeply_ok(module.results(module.processor('Mov', orders)), wanted, ' '.join(map(str, wanted)))

with subtest('The lamps'):
    # Both registers show what an order has done before the first lamp changes for the next one.
    simulation = module.circuit.simulate()
    simulation.run(318)
    pairs = [(5, 0), (5, 5), (12, 5), (3, 5), (3, 3), (10, 3), (10, 10), (0, 10), (5, 10), (5, 5)]
    for number, pair in enumerate(pairs, 1):
        found: set[tuple[int, ...]] = set()
        for _ in range(4):
            shown = simulation.shows
            found.add(tuple(sum(bool(shown[f'{name}{bit}']) << bit for bit in range(module.BITS)) for name in 'AB'))
            simulation.run(module.STEP)
        is_deeply_ok(found, {pair}, f'after the order {number}')
        simulation.run((module.TICK - 4) * module.STEP)

done_testing()
