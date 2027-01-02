import random
import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import Register
from wirematrix.verify import ENGINES, Inputs, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])
PERIODS = (4, 6)


def slot(number: int | None, bits: int, other: int = 0) -> Inputs:
    """An order to write this number, or none, with another one on the inputs that nobody asks for."""
    data = other if number is None else number
    return {'W': number is not None, **{f'D{bit}': bool(data >> bit & 1) for bit in range(bits)}}


with subtest('Cells'):
    for bits in (2, 3):
        for variant, period in enumerate(PERIODS):
            for name, engine in engines.items():
                check_entity(lambda bits=bits: Entity(Register(bits)), variant, engine)
                pass_ok(f'{bits} bits, period {period} in {name}')
    for bits in (4, 5, 8, 16):
        for variant, period in enumerate(PERIODS):
            check_entity(lambda bits=bits: Entity(Register(bits)), variant, fastest)
            pass_ok(f'{bits} bits, period {period}')

with subtest('Ports'):
    for bits in (2, 4, 5, 8, 16):
        for variant, period in enumerate(PERIODS):
            shape = Entity(Register(bits)).element.variants[variant]
            is_ok(len(set(shape.delay.values())), 1, f'{bits} bits change together, period {period}')
            order = ['W', *(f'D{bit}' for bit in reversed(range(bits)))]
            is_deeply_ok(sorted(order, key=lambda name: shape.inputs[name].at[1]), order, 'from the highest bit down')
            is_ok({port.at[0] for port in shape.inputs.values()}, {0}, 'the inputs are at the left')
            is_ok({port.at[0] for port in shape.outputs.values()}, {shape.width - 1}, 'and the outputs at the right')
            heights = [shape.outputs[f'Q{bit}'].at[1] for bit in reversed(range(bits))]
            is_deeply_ok(heights, sorted(heights), 'in the same order')

with subtest('The table of the description'):
    entity = Entity(Register(4))
    shown: list[int] = []
    for number, other in ((None, 7), (5, 0), (None, 7), (None, 0), (2, 0), (None, 0)):
        entity.input.update(slot(number, 4, other))
        entity.logic()
        shown.append(sum(1 << bit for bit in range(4) if entity.output[f'Q{bit}']))
    is_deeply_ok(shown, [0, 0, 5, 5, 5, 2], 'the old number is there until the next period')

with subtest('A long row of orders'):
    rng = random.Random(1)
    for bits in (4, 8, 16):
        for variant, period in enumerate(PERIODS):
            shape = Entity(Register(bits)).element.variants[variant]
            numbers = [rng.getrandbits(bits) if rng.random() < 0.4 else None for _ in range(80)]
            slots = [slot(number, bits, rng.getrandbits(bits)) for number in numbers]
            delay = shape.delay['Q0']
            fired = bench(shape, slots, period, (len(slots) - 1) * period + delay, fastest).fired
            found = [
                sum(1 << bit for bit in range(bits) if place * period + delay in fired[f'Q{bit}'])
                for place in range(len(slots))
            ]
            kept = 0
            wanted: list[int] = []
            for number in numbers:
                wanted.append(kept)
                kept = kept if number is None else number
            is_deeply_ok(found, wanted, f'{bits} bits, period {period}')

with subtest('From one register to another'):
    for period in PERIODS:
        # Both are written at the same time, and the second one gets what the first one had before.
        circuit = Circuit('Chain', period=period)
        one, other = circuit.add(Register(2), at=(20, 20)), circuit.add(Register(2), at=(90, 20))
        write = circuit.add_input('W', at=(0, 0))
        write >> one.W
        write >> other.W
        for bit, y in ((1, 40), (0, 60)):
            circuit.add_input(f'D{bit}', at=(0, y)) >> one.ports[f'D{bit}']
            one.ports[f'Q{bit}'] >> other.ports[f'D{bit}']
            other.ports[f'Q{bit}'] >> circuit.add_output(f'Q{bit}', at=(150, y))
        for name, engine in engines.items():
            check_entity(lambda: circuit, engine=engine)
            pass_ok(f'the cells in {name}, period {period}')
        found: list[int] = []
        for number in (1, 2, 3, None, None, 0, None):
            circuit.input.update(slot(number, 2))
            circuit.logic()
            found.append(circuit.output['Q0'] + 2 * circuit.output['Q1'])
        is_deeply_ok(found, [0, 0, 1, 2, 2, 2, 3], f'the numbers go from one to the other, period {period}')

with subtest('Wrong'):
    throws_ok(lambda: Register(1), re.compile('2 to 16 bits, not 1'), 'a single bit')
    throws_ok(lambda: Register(17), re.compile('2 to 16 bits, not 17'), 'too many')

done_testing()
