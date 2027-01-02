import random

from Pyjo.Test import *

from wirematrix import Circuit, Entity, Period
from wirematrix.golly import find_bgolly
from wirematrix.library import Memory, SerialAdder, Xor
from wirematrix.verify import ENGINES, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
BITS = 32


def slots(pairs: list[tuple[int, int]]) -> list[dict[str, bool]]:
    """The bits of numbers that follow each other at once."""
    return [{'A': bool(a >> bit & 1), 'B': bool(b >> bit & 1)} for a, b in pairs for bit in range(BITS)]


with subtest('Sums'):
    rng = random.Random(1)
    top = 2 ** (BITS - 1) - 1
    # The longest carries first, and then nothing special.
    pairs = [(top, 1), (1, top), (top, top), (0, 0)]
    pairs += [(rng.randrange(top), rng.randrange(top)) for _ in range(8)]
    sums = [a + b for a, b in pairs]

    adder = Entity(SerialAdder)
    given = slots(pairs)
    bits: list[bool] = []
    for inputs in given:
        adder.input.update(inputs)
        adder.logic()
        bits.append(adder.output['S'])
    seen = [sum(bits[start + bit] << bit for bit in range(BITS)) for start in range(0, len(bits), BITS)]
    is_deeply_ok(seen, sums, 'by its logic')

    is_deeply_ok([shape.period for shape in adder.element.variants], [Period(4, 4), Period(6, 6)], 'periods')
    for shape in adder.element.variants:
        period = shape.period.least if shape.period else 0
        delay = shape.delay['S']
        for name, engine in engines.items():
            fired = bench(shape, given, period, len(given) * period + delay, engine).fired['S']
            seen = [
                sum(((start + bit) * period + delay in fired) << bit for bit in range(BITS))
                for start in range(0, len(given), BITS)
            ]
            is_deeply_ok(seen, sums, f'in the cells for {period}, in {name}')

with subtest('Pause'):
    adder = Entity(SerialAdder)
    seen_bits: list[bool] = []
    for a, b in ((True, True), (False, False), (False, False)):
        adder.input.update(A=a, B=b)
        adder.logic()
        seen_bits.append(adder.output['S'])
    is_deeply_ok(seen_bits, [False, True, False], 'a pair of zeros takes the carry')

with subtest('Circuit'):
    for period, number in ((4, 0), (6, 1)):
        # 11 and 14 go around, and so does their sum.
        circuit = Circuit('Sum')
        first = circuit.add(Memory(11, 5, period), at=(0, 0))
        second = circuit.add(Memory(14, 5, period), at=(0, 24))
        adder = circuit.add(SerialAdder, at=(30, 0))
        first.Q >> adder.A
        second.Q >> adder.B
        adder.S >> circuit.add_output('S')
        for name, engine in engines.items():
            check_entity(lambda circuit=circuit: circuit, engine=engine)
            pass_ok(f'the cells in {name}')
        ok(adder.variant == adder.shapes[number], f'the shape for {period} is chosen')
        delay = circuit.element.variants[0].delay['S']
        simulation = circuit.simulate()
        simulation.run(10 * period + delay)
        lit = [(time - delay) // period for time in simulation.history['S']]
        is_ok(sum(1 << slot for slot in lit if slot < 10), 25 + (25 << 5), '11 + 14 = 25, again and again')

    # A small Xor needs 5 generations, so the whole circuit works with 6.
    circuit = Circuit('Slower', period=6)
    xor = circuit.add(Xor, variant=0)
    adder = circuit.add(SerialAdder)
    circuit.add_input('A') >> xor.A
    circuit.add_input('B') >> xor.B
    xor.Y >> adder.A
    circuit.add_input('C') >> adder.B
    adder.S >> circuit.add_output('S')
    is_ok(circuit.element.variants[0].period, Period(6, 6), 'with others')

done_testing()
