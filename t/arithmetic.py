import random
from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'arithmetic')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE.child('circuit.py'))
live = load_module(EXAMPLE.child('arithmetic.py'))

with subtest('example/cpu/arithmetic/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('circuit.py'))], ['Arithmetic'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the cells in {name}')
    for a, b in ((module.A, module.B), (255, 255), (0, 255), (100, 200)):
        wanted = {'Sum': a + b, 'Difference': 256 + a - b, 'Reverse': 256 + b - a}
        is_deeply_ok(module.answers(module.arithmetic('Arithmetic', a, b)), wanted, f'{a} and {b}')

with subtest('example/cpu/arithmetic/arithmetic.py'):
    chance = random.Random(1)
    # The ones below zero are followed by others, which they must not change.
    pairs = [(0, 255), (0, 0), (255, 0), (0, 1), (255, 255)]
    pairs += [(chance.randrange(256), chance.randrange(256)) for _ in range(35)]
    for operation, (engine, count) in product(('add', 'sub'), (('model', 40), ('wireworld', 5), ('bgolly', 40))):
        if engine == 'bgolly' and engine not in engines:
            continue
        lines = [f'{a} {b}\n' for a, b in pairs[:count]]
        wanted = [str(a + b if operation == 'add' else a - b) for a, b in pairs[:count]]
        is_deeply_ok(list(live.calculate(operation, lines, engine)), wanted, f'{operation} in {engine}')
    lines = ['6 13', '0x06,0x0d', '0B110\t13']
    is_deeply_ok(list(live.calculate('sub', lines, 'model')), ['-7', '-0x7', '-0b111'], 'notations')

done_testing()
