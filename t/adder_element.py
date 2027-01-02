import random
import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import Adder
from wirematrix.verify import ENGINES, Inputs, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])
PERIODS = (6, 4)


def slot(a: int, b: int, carry: int, bits: int) -> Inputs:
    numbers = {f'{name}{bit}': bool(number >> bit & 1) for name, number in (('A', a), ('B', b)) for bit in range(bits)}
    return {'CarryIn': bool(carry), **numbers}


def total(outputs: dict[str, bool], bits: int) -> int:
    """The sum together with its last carry."""
    return sum(1 << bit for bit in range(bits) if outputs[f'S{bit}']) + (outputs['Carry'] << bits)


with subtest('Logic'):
    for bits in (2, 3):
        entity = Entity(Adder(bits))
        wrong: list[str] = []
        for a in range(1 << bits):
            for b in range(1 << bits):
                for carry in (0, 1):
                    entity.input.update(slot(a, b, carry, bits))
                    entity.logic()
                    if total(dict(entity.output), bits) != a + b + carry:
                        wrong.append(f'{a} + {b} + {carry}')
        is_deeply_ok(wrong, [], f'all the numbers of {bits} bits')
    entity = Entity(Adder(4))
    for a, b, carry, wanted in ((6, 7, 0, (13, 0)), (9, 9, 0, (2, 1)), (15, 0, 1, (0, 1))):
        entity.input.update(slot(a, b, carry, 4))
        entity.logic()
        found = total(dict(entity.output), 4)
        is_deeply_ok((found % 16, found // 16), wanted, f'{a} + {b} + {carry}, as in the description')

with subtest('Cells'):
    for variant, period in enumerate(PERIODS):
        for name, engine in engines.items():
            check_entity(lambda: Entity(Adder(2)), variant, engine)
            pass_ok(f'2 bits, period {period} in {name}')
    for bits in (3, 4, 5, 8, 16):
        for variant, period in enumerate(PERIODS):
            check_entity(lambda bits=bits: Entity(Adder(bits)), variant, fastest)
            pass_ok(f'{bits} bits, period {period}')

with subtest('Each number of bits'):
    for variant, period in enumerate(PERIODS):
        late: set[int] = set()
        for bits in (2, 3, 6, 9, 11):
            shape = Entity(Adder(bits)).element.variants[variant]
            delays = [shape.delay[f'S{bit}'] for bit in range(bits)]
            late |= {after - before for before, after in zip(delays, delays[1:], strict=False)}
            order = ['CarryIn', *(f'{name}{bit}' for bit in range(bits) for name in 'AB')]
            heights = [shape.inputs[name].at[1] for name in order]
            ok(heights == sorted(heights), f'{bits} bits, period {period}: the inputs are from the lowest bit down')
            is_ok({port.at[0] for port in shape.inputs.values()}, {0}, 'at the left')
            is_ok({port.at[0] for port in shape.outputs.values()}, {shape.width - 1}, 'and the outputs at the right')
            heights = [shape.outputs[name].at[1] for name in (*(f'S{bit}' for bit in range(bits)), 'Carry')]
            ok(heights == sorted(heights), 'in the same order')
        is_ok(len(late), 1, f'each bit is later than the one before by the same time, period {period}')

with subtest('A long row of numbers'):
    rng = random.Random(1)
    for bits in (4, 8, 16):
        for variant, period in enumerate(PERIODS):
            shape = Entity(Adder(bits)).element.variants[variant]
            highest = (1 << bits) - 1
            # In each second one the carry goes through all the bits.
            numbers: list[tuple[int, int, int]] = []
            for _ in range(40):
                number = rng.getrandbits(bits)
                numbers.append((rng.getrandbits(bits), rng.getrandbits(bits), rng.getrandbits(1)))
                numbers.append((number, highest - number, rng.getrandbits(1)))
            slots = [slot(a, b, carry, bits) for a, b, carry in numbers]
            last = (len(slots) - 1) * period + max(shape.delay.values())
            fired = bench(shape, slots, period, last, fastest).fired
            found = [
                total({name: place * period + delay in fired[name] for name, delay in shape.delay.items()}, bits)
                for place in range(len(slots))
            ]
            is_deeply_ok(found, [sum(number) for number in numbers], f'{bits} bits, period {period}')

with subtest('Two of them in a row'):
    for period in PERIODS:
        circuit = Circuit('Both', period=period)
        low, high = circuit.add(Adder(2), at=(20, 20)), circuit.add(Adder(2), at=(160, 90))
        circuit.add_input('CarryIn', at=(0, 20)) >> low.CarryIn
        for part, first in ((low, 0), (high, 2)):
            for bit in range(2):
                for name in 'AB':
                    port = part.ports[f'{name}{bit}']
                    circuit.add_input(f'{name}{first + bit}', at=(0, port.at[1])) >> port
                port = part.ports[f'S{bit}']
                port >> circuit.add_output(f'S{first + bit}', at=(300, port.at[1]))
        low.Carry >> high.CarryIn
        high.Carry >> circuit.add_output('Carry', at=(300, high.Carry.at[1]))
        check_entity(lambda: circuit, engine=fastest)
        pass_ok(f'the cells, period {period}')
        wrong: list[str] = []
        for a in range(16):
            for b in range(16):
                circuit.input.update(slot(a, b, 0, 4))
                circuit.logic()
                if total(dict(circuit.output), 4) != a + b:
                    wrong.append(f'{a} + {b}')
        is_deeply_ok(wrong, [], f'numbers of 4 bits, period {period}')

with subtest('Without a carry from the outside'):
    for period in PERIODS:
        circuit = Circuit('Plain', period=period)
        adder = circuit.add(Adder(3), at=(10, 10))
        circuit.ground(adder.CarryIn)
        for name, port in adder.ports.items():
            if name[0] in 'AB':
                circuit.add_input(name, at=(0, port.at[1])) >> port
            elif name != 'CarryIn':
                port >> circuit.add_output(name, at=(110, port.at[1]))
        check_entity(lambda: circuit, engine=fastest)
        pass_ok(f'the cells, period {period}')
        circuit.input.update({name: on for name, on in slot(5, 6, 0, 3).items() if name != 'CarryIn'})
        circuit.logic()
        is_ok(total(dict(circuit.output), 3), 11, 'the sum')

with subtest('Wrong'):
    throws_ok(lambda: Adder(1), re.compile('2 to 16 bits, not 1'), 'a single bit')
    throws_ok(lambda: Adder(17), re.compile('2 to 16 bits, not 17'), 'too many')

done_testing()
