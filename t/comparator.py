from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'comparator', 'circuit.py')
README = EXAMPLE.sibling('README.md')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE)


def answer(a: int, b: int) -> str:
    return 'A > B' if a > b else 'A < B' if a < b else 'A = B'


with subtest('example/cpu/comparator/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['Comparator'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the cells in {name}')
    seen = module.answers(module.circuit)
    is_deeply_ok(seen, [answer(module.NUMBER, guess) for guess in module.GUESSES], 'the answers')
    lines = [f'A = {module.NUMBER:3}, B = {b:3}: {text}\n' for b, text in zip(module.GUESSES, seen, strict=True)]
    ok(f'```text\n{"".join(lines)}```\n' in (README.slurp('UTF-8') or ''), 'the ones in the README')

with subtest('Lamps'):
    # Each lamp has its cells below its output. In the middle of the time of an answer only one of them is lit.
    shape = module.circuit.element.variants[0]
    grid = shape.cells.run(module.COUNT * module.TICK + module.TICK // 2 + max(shape.delay.values()))
    for guess in module.GUESSES:
        grid = grid.run(module.TICK)
        lit = [
            module.ANSWERS[place]
            for place, port in shape.outputs.items()
            if any(
                state == HEAD and port.at[0] - 24 < x < port.at[0] - 4 and port.at[1] < y < port.at[1] + 24
                for (x, y), state in grid.items()
            )
        ]
        is_deeply_ok(lit, [answer(module.NUMBER, guess)], f'the lamp for {guess}')

with subtest('Other numbers'):
    for number, guesses in ((0, [0, 1, 255, 0]), (255, [255, 254, 127, 0]), (128, [127, 128, 129, 192]), (77, [78])):
        seen = module.answers(module.comparison('Comparator', number, guesses))
        wanted = [answer(number, guess) for guess in guesses + guesses[-1:] * (4 - len(guesses))]
        is_deeply_ok(seen, wanted, f'{number} and {guesses}')

with subtest('example/cpu/comparator/one_bit.py'):
    one_bit = load_module(EXAMPLE.sibling('one_bit.py'))
    for name, engine in engines.items():
        check_entity(lambda: one_bit.circuit, engine=engine)
        pass_ok(f'the cells in {name}')
    for a, b in product((False, True), repeat=2):
        is_ok(one_bit.answer(one_bit.one_bit('OneBit', a, b)), answer(a, b), f'{a:d} and {b:d}')

with subtest('example/cpu/comparator/four_bits.py'):
    four_bits = load_module(EXAMPLE.sibling('four_bits.py'))
    link, chain = four_bits.circuits
    # In bgolly only, as the built-in simulator takes minutes for 8 inputs.
    for circuit in (link, chain):
        if 'bgolly' in engines:
            check_entity(lambda circuit=circuit: circuit, engine=engines['bgolly'])
            pass_ok(f'the cells of {circuit.name}')
        else:
            skip('no bgolly', 1)
    for circuit, bits in (
        (chain, 4),
        (four_bits.comparator('Chain', bits=2), 2),
        (four_bits.comparator('Chain', bits=3), 3),
    ):
        wrong: list[tuple[int, int]] = []
        for a, b in product(range(2**bits), repeat=2):
            four_bits.put(circuit, a, b, bits)
            if four_bits.answer(circuit) != answer(a, b):
                wrong.append((a, b))
        is_deeply_ok(wrong, [], f'all the numbers of {bits} bits')

done_testing()
