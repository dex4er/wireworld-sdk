from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import Multiplexer
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'basic', 'multiplexer', 'circuit.py')
README = EXAMPLE.sibling('README.md')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('In a circuit'):
    for period, number in ((4, 1), (6, 0)):
        circuit = Circuit('Chosen', period=period)
        chosen = circuit.add(Multiplexer)
        for name in ('A', 'B', 'S'):
            circuit.add_input(name) >> chosen.ports[name]
        chosen.Y >> circuit.add_output('Y')
        for name, engine in engines.items():
            check_entity(lambda circuit=circuit: circuit, engine=engine)
            pass_ok(f'period {period}, the cells in {name}')
        ok(chosen.variant == chosen.shapes[number], f'the shape for {period} is chosen')
    shapes = Entity(Multiplexer).element.variants
    ok(not any(shape.clocked for shape in shapes), 'no clock inside')

module = load_module(EXAMPLE)

with subtest('example/basic/multiplexer/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['Multiplexer'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the cells in {name}')
    seen = module.seen(module.circuit)
    is_deeply_ok(seen, module.LIGHTS, 'the lamp shows all of them')
    lines = ''.join(f'D{number}  {light}\n' for number, light in enumerate(seen))
    ok(f'```text\n{lines}```\n' in (README.slurp('UTF-8') or ''), 'the ones in the README')
    seen = module.seen(module.lighthouses('Multiplexer', [2, 0, 3]))
    is_deeply_ok(seen, [module.LIGHTS[number] for number in (2, 0, 3, 3)], 'in another order')

with subtest('Lamp'):
    # The cells below the output, two signals after each moment of light or dark has begun, when the rings are full.
    shape = module.circuit.element.variants[0]
    x, y = shape.outputs['Y'].at
    step = module.MOMENT * module.STEP
    grid = shape.cells.run(module.COUNT * module.ROUND + shape.delay['Y'] + 2 * module.STEP)
    light = ''
    for _ in range(module.COUNT * len(module.LIGHTS[0])):
        heads = [
            point for point, state in grid.items() if state == HEAD and x - 20 < point[0] < x and y < point[1] < y + 19
        ]
        light += '#' if len(heads) > 3 else '.'
        grid = grid.run(step)
    is_ok(light, ''.join(module.LIGHTS), 'the rings light in the same rhythm')

with subtest('example/basic/multiplexer/textbook.py'):
    textbook = load_module(EXAMPLE.sibling('textbook.py')).textbook
    for period, (name, engine) in product((6, 4), engines.items()):
        check_entity(lambda period=period: textbook('Textbook', period), engine=engine)
        pass_ok(f'period {period}, the cells in {name}')

with subtest('example/basic/multiplexer/four_inputs.py'):
    four = load_module(EXAMPLE.sibling('four_inputs.py'))
    for circuit in four.circuits:
        wrong: list[tuple[int, int]] = []
        for number, data in product(range(4), range(16)):
            four.put(circuit, number, data)
            if four.answer(circuit) != bool(data >> number & 1):
                wrong.append((number, data))
        is_deeply_ok(wrong, [], f'{circuit.name}, all the inputs')
        for name, engine in engines.items():
            check_entity(lambda circuit=circuit: circuit, engine=engine)
            pass_ok(f'{circuit.name}, the cells in {name}')

done_testing()
