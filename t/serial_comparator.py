import random
from collections.abc import Sequence
from itertools import product

from Pyjo.Test import *

from wirematrix import Circuit, Entity, Period
from wirematrix.golly import find_bgolly
from wirematrix.library import Clock, Memory, SerialComparator
from wirematrix.verify import ENGINES, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
BITS = 16


def slots(pairs: Sequence[tuple[int, ...]], bits: int, pause: int = 0) -> list[dict[str, bool]]:
    """The bits of numbers that follow each other, with a signal on Start for the lowest ones."""
    return [
        {'A': bool(a >> bit & 1), 'B': bool(b >> bit & 1), 'Start': bit == 0}
        for a, b in pairs
        for bit in range(bits + pause)
    ]


def answer(a: int, b: int) -> tuple[bool, bool]:
    return a > b, a == b


def answers(given: list[dict[str, bool]]) -> list[tuple[bool, bool]]:
    """What the logic says in each period."""
    comparator = Entity(SerialComparator)
    seen: list[tuple[bool, bool]] = []
    for inputs in given:
        comparator.input.update(inputs)
        comparator.logic()
        seen.append((comparator.output['Greater'], comparator.output['Equal']))
    return seen


with subtest('Logic'):
    pairs = list(product(range(8), repeat=2))
    wanted = [answer(a, b) for a, b in pairs]
    seen = answers([*slots(pairs, 3), {'A': False, 'B': False, 'Start': True}])
    is_deeply_ok(seen[3::3], wanted, 'the next start finds the answer, for all numbers of 3 bits')
    seen = answers(slots(pairs, 3, pause=2))
    is_deeply_ok([seen[3::5], seen[4::5]], [wanted, wanted], 'and it stays in a pause')
    is_deeply_ok(answers(slots([(1, 2)], 2, pause=1)), [(False, False), (True, False), (False, False)], 'on the way')

with subtest('Cells'):
    rng = random.Random(1)
    top = 2**BITS - 1
    # The ones that differ only at one end first, and then nothing special.
    pairs = [(top, top), (top, top - 1), (0, 1), (0, 0), (1 << BITS - 1, top >> 1), (top >> 1, 1 << BITS - 1), (0, 0)]
    pairs += [(rng.randrange(top), rng.randrange(top)) for _ in range(8)]
    pairs += [(number, number ^ 1 << rng.randrange(BITS)) for number in (rng.randrange(top) for _ in range(8))]
    given = [*slots(pairs, BITS), {'A': False, 'B': False, 'Start': True}]
    shapes = Entity(SerialComparator).element.variants
    is_deeply_ok([shape.period for shape in shapes], [Period(4, 4), Period(6, 6)], 'periods')
    for shape in shapes:
        period = shape.period.least if shape.period else 0
        for name, engine in engines.items():
            fired = bench(shape, given, period, len(given) * period + max(shape.delay.values()), engine).fired
            seen = [
                (time + shape.delay['Greater'] in fired['Greater'], time + shape.delay['Equal'] in fired['Equal'])
                for time in range(BITS * period, len(given) * period, BITS * period)
            ]
            is_deeply_ok(seen, [answer(a, b) for a, b in pairs], f'period {period}, in {name}')

with subtest('Circuit'):
    for period, number in ((4, 0), (6, 1)):
        for a, b in ((11, 14), (14, 11), (11, 11)):
            circuit = Circuit('Compared')
            first = circuit.add(Memory(a, 4, period), at=(0, 0))
            second = circuit.add(Memory(b, 4, period), at=(0, 24))
            clock = circuit.add(Clock(4 * period, pace=period), at=(0, 48))
            comparator = circuit.add(SerialComparator, at=(40, 10))
            first.Q >> comparator.A
            second.Q >> comparator.B
            clock.Y >> comparator.Start
            comparator.Greater >> circuit.add_output('Greater')
            comparator.Equal >> circuit.add_output('Equal')
            for name, engine in engines.items():
                check_entity(lambda circuit=circuit: circuit, engine=engine)
                pass_ok(f'{a} and {b}, the cells in {name}')
            ok(comparator.variant == comparator.shapes[number], f'the shape for {period} is chosen')

done_testing()
