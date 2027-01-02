import random
from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import Decoder
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'ram')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('Decoder in a circuit'):
    shapes = Entity(Decoder).element.variants
    ok(not any(shape.clocked for shape in shapes), 'no clock inside')
    for period, number in ((4, 1), (6, 0)):
        circuit = Circuit('Chosen', period=period)
        decoder = circuit.add(Decoder)
        for name in ('E', 'A1', 'A0'):
            circuit.add_input(name) >> decoder.ports[name]
        for name in ('Y3', 'Y2', 'Y1', 'Y0'):
            decoder.ports[name] >> circuit.add_output(name)
        for name, engine in engines.items():
            check_entity(lambda circuit=circuit: circuit, engine=engine)
            pass_ok(f'period {period}, the cells in {name}')
        ok(decoder.variant == shapes[number], f'the shape for {period} is chosen')

ram = load_module(EXAMPLE.child('ram.py'))
module = load_module(EXAMPLE.child('circuit.py'))
live = load_module(EXAMPLE.child('store.py'))

with subtest('example/cpu/ram/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('circuit.py'))], ['Ram'], 'circuits')
    for circuit, (name, engine) in product((ram.circuit, module.circuit), engines.items()):
        check_entity(lambda circuit=circuit: circuit, engine=engine)
        pass_ok(f'{circuit.name}, the cells in {name}')
    is_deeply_ok(module.answers(module.circuit), [5, 9, 12, 3, 3, 9, 5, 12], 'what has been written')
    other = module.computer('Ram', module.program('0=1,1=2,0,0=7,1'))
    is_deeply_ok(module.answers(other), [7, 2, 1, 1, 2, 2, 2, 2], 'the old number comes out, and then the new one')
    # What is written stays as it is from the second round on, so the animation has no jump.
    grid = module.circuit.element.variants[0].cells.run(6 * module.ROUND)
    ok(grid.run(module.ROUND) == grid, 'a round ends as it has begun')
    ok(grid.run(module.ROUND // 2) != grid, 'and not earlier')

with subtest('example/cpu/ram/store.py'):
    chance = random.Random(1)
    numbers = [0] * ram.CELLS
    lines: list[str] = []
    wanted: list[int] = []
    for _ in range(100):
        cell, number = chance.randrange(ram.CELLS), chance.randrange(1 << ram.BITS)
        wanted.append(numbers[cell])
        if chance.random() < 0.5:
            lines.append(f'{cell}={number}\n')
            numbers[cell] = number
        else:
            lines.append(f'{cell}\n')
    is_deeply_ok(list(live.store(lines, 'model')), wanted, 'orders at random')
    for name, count in (('wireworld', 10), ('bgolly', 100)):
        if name in engines:
            is_deeply_ok(list(live.store(lines[:count], name)), wanted[:count], f'{count} of them in {name}')
    # The next line is read only when the answer to the one before is there.
    asked: list[str] = []

    def typed() -> object:
        for line in ('2=13', '2', '1'):
            asked.append(line)
            yield line

    is_deeply_ok(
        [(number, len(asked)) for number in live.store(typed(), 'model')], [(0, 1), (13, 2), (0, 3)], 'in turns'
    )

done_testing()
