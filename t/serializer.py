import random
import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity, Period
from wirematrix.golly import find_bgolly
from wirematrix.library import Clock, FlipFlopT, Memory, Serializer
from wirematrix.verify import ENGINES, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])
PERIODS = (4, 6)

with subtest('Cells'):
    for bits in (2, 3):
        for variant, period in enumerate(PERIODS):
            for name, engine in engines.items():
                check_entity(lambda bits=bits: Entity(Serializer(bits)), variant, engine)
                pass_ok(f'{bits} bits, period {period} in {name}')
    for bits in (4, 5, 8, 16):
        for variant, period in enumerate(PERIODS):
            check_entity(lambda bits=bits: Entity(Serializer(bits)), variant, fastest)
            pass_ok(f'{bits} bits, period {period}')

with subtest('Ports'):
    shape = Entity(Serializer(3)).element.variants[1]
    is_deeply_ok(sorted(shape.inputs), ['C', 'D0', 'D1', 'D2'], 'the inputs')
    left = [shape.inputs[name].at[0] for name in ('C', 'D2', 'D1', 'D0')]
    is_deeply_ok(left, sorted(left), 'the highest bit is at the left, as in Rom')
    is_deeply_ok({shape.inputs[name].at[1] for name in shape.inputs}, {0}, 'all of them are at the top')

with subtest('Numbers one after another'):
    # The inputs change all the time, and only what is there with the order counts.
    rng = random.Random(1)
    for bits in (4, 8):
        for variant, period in enumerate(PERIODS):
            shape = Entity(Serializer(bits)).element.variants[variant]
            words = [rng.getrandbits(bits) for _ in range(12)]
            slots = [
                {'C': place == 0}
                | {f'D{bit}': bool((word if place == 0 else rng.getrandbits(bits)) >> bit & 1) for bit in range(bits)}
                for word in words
                for place in range(bits)
            ]
            until = len(slots) * period + shape.delay['Q']
            fired = bench(shape, slots, period, until, fastest).fired['Q']
            found = [
                sum(1 << bit for bit in range(bits) if (n * bits + bit) * period + shape.delay['Q'] in fired)
                for n in range(len(words))
            ]
            is_deeply_ok(found, words, f'{bits} bits without a pause, period {period}')

with subtest('Orders that come too early'):
    serializer = Entity(Serializer(3))
    out: list[bool] = []
    for order, number in ((True, 0b110), (True, 0b001), (False, 0b111), (False, 0), (False, 0)):
        serializer.input.update({'C': order} | {f'D{bit}': bool(number >> bit & 1) for bit in range(3)})
        serializer.logic()
        out.append(serializer.output['Q'])
    is_deeply_ok(out, [False, True, True, False, False], 'both numbers are mixed')

with subtest('Circuit'):

    def sent(period: int) -> Circuit:
        """The state of a flip-flop and a signal that is always there, sent in each fourth period."""
        circuit = Circuit('Sent', period=period)
        flip_flop = circuit.add(FlipFlopT)
        serializer = circuit.add(Serializer(2))
        circuit.add_input('T') >> flip_flop.T
        circuit.add(Memory(1, 4, period)).Q >> serializer.C
        circuit.add(Clock(period)).Y >> serializer.D0
        flip_flop.Q >> serializer.D1
        serializer.Q >> circuit.add_output('Q')
        return circuit

    for period in PERIODS:
        is_ok(sent(period).element.variants[0].period, Period(period, period), f'period {period}')
        for name, engine in engines.items():
            check_entity(lambda: sent(period), engine=engine)
            pass_ok(f'the cells in {name}, period {period}')

with subtest('Wrong'):
    throws_ok(lambda: Serializer(1), re.compile('2 to 16 bits, not 1'), 'a single bit')
    throws_ok(lambda: Serializer(17), re.compile('2 to 16 bits, not 17'), 'too many')

done_testing()
