import random
import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity, Period
from wirematrix.golly import find_bgolly
from wirematrix.library import FlipFlopT, Rom
from wirematrix.verify import ENGINES, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])
PERIODS = (4, 6)
ROUND = 16

rng = random.Random(1)
TABLES = {
    '2 words of 1 bit': ([1, 0], 1),
    '4 words of 4 bits': ([3, 5, 2, 7], 4),
    '5 words of 3 bits': ([7, 0, 5, 2, 6], 3),
    '16 words of 12 bits': ([rng.getrandbits(12) for _ in range(16)], 12),
}

with subtest('Cells'):
    for name, (words, bits) in TABLES.items():
        for variant, period in enumerate(PERIODS):
            for engine in engines:
                check_entity(lambda words=words, bits=bits: Entity(Rom(words, bits)), variant, ENGINES[engine])
                pass_ok(f'{name}, period {period} in {engine}')

with subtest('Ports'):
    for count, lines in ((2, 1), (3, 2), (4, 2), (5, 3), (8, 3), (9, 4), (16, 4)):
        shape = Entity(Rom([1] * count, 2)).element.variants[1]
        is_deeply_ok(list(shape.inputs), [f'A{line}' for line in range(lines)], f'the address of {count} words')
    is_deeply_ok(list(shape.outputs), ['Q0', 'Q1'], 'the word')
    left = [shape.outputs[name].at[0] for name in ('Q1', 'Q0')]
    is_deeply_ok(left, sorted(left), 'the highest bit is at the left')

with subtest('Each word'):
    words, bits = TABLES['16 words of 12 bits']
    for variant, period in enumerate(PERIODS):
        shape = Entity(Rom(words, bits)).element.variants[variant]
        # The address stays for two rounds, so that a pulse comes with it and what it finds is there for a while.
        slots = [
            {f'A{line}': bool(number >> line & 1) for line in range(4)}
            for number in range(16)
            for _ in range(2 * ROUND)
        ]
        last = (len(slots) - 1) * period
        fired = bench(shape, slots, period, last + max(shape.delay.values()), fastest).fired
        found = [
            sum(
                1 << bit
                for bit in range(bits)
                if (2 * ROUND * (number + 1) - 1) * period + shape.delay[f'Q{bit}'] in fired[f'Q{bit}']
            )
            for number in range(16)
        ]
        is_deeply_ok(found, words, f'all of them, period {period}')

with subtest('Missing words'):
    rom = Entity(Rom([7, 7, 7, 7, 7], 3))
    rom.input.update(A0=True, A1=False, A2=True)
    for _ in range(3 * ROUND):
        rom.logic()
    is_deeply_ok(dict(rom.output), {'Q0': False, 'Q1': False, 'Q2': False}, 'they are 0')
    rom.input.update(A0=False)
    for _ in range(3 * ROUND):
        rom.logic()
    is_deeply_ok(dict(rom.output), {'Q0': True, 'Q1': True, 'Q2': True}, 'and the last one is not')

with subtest('Circuit'):

    def steps(period: int | None = None) -> Circuit:
        """A program that goes on with each signal on T."""
        circuit = Circuit('Steps', period=period)
        step = circuit.add(FlipFlopT)
        rom = circuit.add(Rom([1, 2], 2))
        circuit.add_input('T') >> step.T
        step.Q >> rom.A0
        for bit in range(2):
            rom.ports[f'Q{bit}'] >> circuit.add_output(f'Q{bit}')
        return circuit

    is_deeply_ok(
        [steps(period).element.variants[0].period for period in (None, 6)], [Period(4, 4), Period(6, 6)], 'periods'
    )
    for period in PERIODS:
        for name, engine in engines.items():
            check_entity(lambda: steps(period), engine=engine)
            pass_ok(f'the cells in {name}, period {period}')

with subtest('Wrong'):
    throws_ok(lambda: Rom([1], 1), re.compile('2 to 16 words, not 1'), 'a single word')
    throws_ok(lambda: Rom([0] * 17, 1), re.compile('2 to 16 words, not 17'), 'too many')
    throws_ok(lambda: Rom([0, 4], 2), re.compile('4 does not fit into 2 bits'), 'a word that is too long')
    throws_ok(lambda: Rom([0, -1], 2), re.compile('-1 does not fit'), 'a negative one')
    throws_ok(lambda: Rom([0, 0], 0), re.compile('at least 1 bit'), 'no bits')

done_testing()
