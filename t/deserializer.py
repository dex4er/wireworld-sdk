import random
import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import Clock, Deserializer, Memory, Serializer
from wirematrix.verify import ENGINES, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])
PERIODS = (4, 6)

with subtest('Cells'):
    for bits in (2, 3):
        for variant, period in enumerate(PERIODS):
            for name, engine in engines.items():
                check_entity(lambda bits=bits: Entity(Deserializer(bits)), variant, engine)
                pass_ok(f'{bits} bits, period {period} in {name}')
    for bits in (4, 5, 8, 16):
        for variant, period in enumerate(PERIODS):
            check_entity(lambda bits=bits: Entity(Deserializer(bits)), variant, fastest)
            pass_ok(f'{bits} bits, period {period}')

with subtest('Ports'):
    for variant, period in enumerate(PERIODS):
        shape = Entity(Deserializer(4)).element.variants[variant]
        places = [shape.outputs[f'Q{bit}'].at for bit in reversed(range(4))]
        is_deeply_ok(places, sorted(places), f'the highest bit is at the left, period {period}')
        is_ok({y for _, y in places}, {shape.height - 1}, 'all the outputs are at the bottom')
        is_ok({port.at[0] for port in shape.inputs.values()}, {0}, 'and the inputs at the left')

with subtest('The table of the description'):
    deserializer = Entity(Deserializer(4))
    shown: list[int] = []
    for data, order in zip('1100001000', '0000100010', strict=True):
        deserializer.input.update({'D': data == '1', 'C': order == '1'})
        deserializer.logic()
        shown.append(sum(1 << bit for bit in range(4) if deserializer.output[f'Q{bit}']))
    is_deeply_ok(shown, [0] * 5 + [3] * 4 + [4], 'first 3 and then 4')

with subtest('Numbers one after another'):
    rng = random.Random(1)
    for bits in (4, 8):
        for variant, period in enumerate(PERIODS):
            shape = Entity(Deserializer(bits)).element.variants[variant]
            words = [rng.getrandbits(bits) for _ in range(12)]
            slots = [{'D': bool(word >> bit & 1), 'C': bit == 0} for word in [*words, 0] for bit in range(bits)]
            last = max(shape.delay.values())
            fired = bench(shape, slots, period, (len(slots) - 1) * period + last, fastest).fired
            found = [
                [
                    sum(1 << bit for bit in range(bits) if slot * period + shape.delay[f'Q{bit}'] in fired[f'Q{bit}'])
                    # Each period in which the number is there.
                    for slot in range((place + 1) * bits + 1, min((place + 2) * bits + 1, len(slots)))
                ]
                for place in range(len(words))
            ]
            is_deeply_ok(
                [set(row) for row in found], [{word} for word in words], f'{bits} bits without a pause, period {period}'
            )

with subtest('From one end of a wire to the other'):

    def cable(period: int) -> Circuit:
        """A number that is always there goes through a single wire, and comes out as it was."""
        circuit = Circuit('Cable', period=period)
        serializer = circuit.add(Serializer(2))
        deserializer = circuit.add(Deserializer(2))
        order = circuit.add(Memory(1, 2, period))
        on = circuit.add(Clock(period))
        on.Y >> serializer.D1
        order.Q >> serializer.C
        order.Q >> deserializer.C
        serializer.Q >> deserializer.D
        deserializer.Q0 >> circuit.add_output('Q0')
        deserializer.Q1 >> circuit.add_output('Q1')
        circuit.add_input('D0') >> serializer.D0
        return circuit

    for period in PERIODS:
        for name, engine in engines.items():
            check_entity(lambda period=period: cable(period), engine=engine)
            pass_ok(f'the cells in {name}, period {period}')

with subtest('Wrong'):
    throws_ok(lambda: Deserializer(1), re.compile('2 to 16 bits, not 1'), 'a single bit')
    throws_ok(lambda: Deserializer(17), re.compile('2 to 16 bits, not 17'), 'too many')

done_testing()
