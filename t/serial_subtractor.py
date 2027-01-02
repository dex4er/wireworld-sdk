import random

from Pyjo.Test import *

from wirematrix import Circuit, Entity, Period
from wirematrix.golly import find_bgolly
from wirematrix.library import Memory, SerialSubtractor
from wirematrix.verify import ENGINES, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
BITS = 16
# One place more, which pays the debt.
PLACES = BITS + 1
TOP = 1 << BITS


def slots(pairs: list[tuple[int, int]]) -> list[dict[str, bool]]:
    """The bits of numbers that follow each other at once."""
    return [{'A': bool((a + TOP) >> bit & 1), 'B': bool(b >> bit & 1)} for a, b in pairs for bit in range(PLACES)]


def numbers(bits: list[bool]) -> list[int]:
    """The differences, also the ones below zero."""
    return [sum(bits[start + bit] << bit for bit in range(PLACES)) - TOP for start in range(0, len(bits), PLACES)]


with subtest('Differences'):
    rng = random.Random(1)
    # The longest debts first, paid and not paid, and then nothing special.
    pairs = [(TOP - 1, 1), (0, 1), (0, TOP - 1), (TOP // 2, 1), (5, 5), (0, 0)]
    pairs += [(rng.randrange(TOP), rng.randrange(TOP)) for _ in range(14)]
    wanted = [a - b for a, b in pairs]

    subtractor = Entity(SerialSubtractor)
    given = slots(pairs)
    bits: list[bool] = []
    for inputs in given:
        subtractor.input.update(inputs)
        subtractor.logic()
        bits.append(subtractor.output['D'])
    is_deeply_ok(numbers(bits), wanted, 'by its logic')

    is_deeply_ok([shape.period for shape in subtractor.element.variants], [Period(4, 4), Period(6, 6)], 'periods')
    for shape in subtractor.element.variants:
        period = shape.period.least if shape.period else 0
        delay = shape.delay['D']
        for name, engine in engines.items():
            fired = bench(shape, given, period, len(given) * period + delay, engine).fired['D']
            seen = numbers([slot * period + delay in fired for slot in range(len(given))])
            is_deeply_ok(seen, wanted, f'in the cells for {period}, in {name}')

with subtest('Debt'):
    subtractor = Entity(SerialSubtractor)
    seen_bits: list[bool] = []
    for a, b in ((False, True), (False, False), (False, False), (True, False), (False, False)):
        subtractor.input.update(A=a, B=b)
        subtractor.logic()
        seen_bits.append(subtractor.output['D'])
    is_deeply_ok(seen_bits, [True, True, True, False, False], 'only a 1 on A pays it')

with subtest('Circuit'):
    for period, number in ((4, 0), (6, 1)):
        # 11 and 14 go around, each with a place more.
        circuit = Circuit('Difference')
        first = circuit.add(Memory(11 + 16, 5, period), at=(0, 0))
        second = circuit.add(Memory(14, 5, period), at=(0, 24))
        subtractor = circuit.add(SerialSubtractor, at=(30, 0))
        first.Q >> subtractor.A
        second.Q >> subtractor.B
        subtractor.D >> circuit.add_output('D')
        for name, engine in engines.items():
            check_entity(lambda circuit=circuit: circuit, engine=engine)
            pass_ok(f'the cells in {name}')
        ok(subtractor.variant == subtractor.shapes[number], f'the shape for {period} is chosen')
        delay = circuit.element.variants[0].delay['D']
        simulation = circuit.simulate()
        simulation.run(10 * period + delay)
        lit = {(time - delay) // period for time in simulation.history['D']}
        answers = [sum((start + bit in lit) << bit for bit in range(5)) - 16 for start in (0, 5)]
        is_deeply_ok(answers, [-3, -3], '11 - 14 = -3, again and again')

done_testing()
