import random
from collections.abc import Callable
from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'bitwise')
# The same in Python.
WANTED: dict[str, Callable[[int, int], int]] = {
    'and': lambda a, b: a & b,
    'nand': lambda a, b: ~(a & b),
    'or': lambda a, b: a | b,
    'nor': lambda a, b: ~(a | b),
    'xor': lambda a, b: a ^ b,
    'xnor': lambda a, b: ~(a ^ b),
    'imply': lambda a, b: ~a | b,
    'nimply': lambda a, b: a & ~b,
    'not': lambda a, _: ~a,
}

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE.child('circuit.py'))
live = load_module(EXAMPLE.child('bitwise.py'))


def wanted(operation: str, a: int, b: int) -> int:
    return WANTED[operation](a, b) & 0xFF


with subtest('example/cpu/bitwise/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('circuit.py'))], ['Bitwise'], 'circuits')
    is_deeply_ok(sorted(module.GATES), sorted(WANTED), 'all the gates')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the cells in {name}')
    for a, b in ((module.A, module.B), (202, 15), (0, 0), (255, 255)):
        answers = {name.lower(): number for name, number in module.answers(module.gates('Bitwise', a, b)).items()}
        is_deeply_ok(answers, {operation: wanted(operation, a, b) for operation in WANTED}, f'{a} and {b}')
    for kind in module.GATES:
        circuit = live.single(kind)
        pins = [pin.at[1] for name, pin in circuit.pins.items() if name == 'Y']
        is_deeply_ok(pins, [circuit.parts[0].Y.at[1]], f'{kind}: the answer goes straight')

with subtest('example/cpu/bitwise/bitwise.py'):
    chance = random.Random(1)
    pairs = [(chance.randrange(256), chance.randrange(256)) for _ in range(30)]
    for operation, (engine, count) in product(WANTED, (('model', 30), ('wireworld', 3), ('bgolly', 30))):
        if engine == 'bgolly' and engine not in engines:
            continue
        lines = [f'{a}\n' if operation == 'not' else f'{a} {b}\n' for a, b in pairs[:count]]
        right = [str(wanted(operation, a, b)) for a, b in pairs[:count]]
        is_deeply_ok(list(live.calculate(operation, lines, engine)), right, f'{operation} in {engine}')
    notations = ['202 15', '0xca,0x0f', '0b11001010\t15', '0XCA 15']
    is_deeply_ok(list(live.calculate('and', notations, 'model')), ['10', '0x0a', '0b00001010', '0x0a'], 'notations')

done_testing()
