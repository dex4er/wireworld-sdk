import random
import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import Counter
from wirematrix.verify import ENGINES, Inputs, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])
PERIODS = (4, 6)

with subtest('Cells'):
    for bits in (2, 3):
        for variant, period in enumerate(PERIODS):
            for name, engine in engines.items():
                check_entity(lambda bits=bits: Entity(Counter(bits)), variant, engine)
                pass_ok(f'{bits} bits, period {period} in {name}')
    for bits in range(4, 17):
        for variant, period in enumerate(PERIODS):
            check_entity(lambda bits=bits: Entity(Counter(bits)), variant, fastest)
            pass_ok(f'{bits} bits, period {period}')

with subtest('Ports'):
    for bits in (2, 4, 16):
        for variant, period in enumerate(PERIODS):
            shape = Entity(Counter(bits)).element.variants[variant]
            places = [shape.outputs[f'Q{bit}'].at for bit in range(bits)]
            is_ok({y for _, y in places}, {shape.height - 1}, f'{bits} bits, period {period}: the number leaves below')
            steps = {
                (right - left, shape.delay[f'Q{bit + 1}'] - shape.delay[f'Q{bit}'])
                for bit, ((left, _), (right, _)) in enumerate(zip(places, places[1:], strict=False))
            }
            is_ok(len(steps), 1, 'each bit is as far from the next one, and as much later')
            is_ok({shape.inputs[name].at[0] for name in 'RC'}, {0}, 'the inputs are at the left')
            is_ok(shape.outputs['Carry'].at[0], shape.width - 1, 'and the carry at the right')


def count(slots: list[Inputs], bits: int) -> list[tuple[int, bool]]:
    """What is on the outputs in each slot, by the rules of the description."""
    number, over = 0, False
    shown: list[tuple[int, bool]] = []
    for slot in slots:
        shown.append((number, over))
        over = slot['C'] and not slot['R'] and number == (1 << bits) - 1
        number = 0 if slot['R'] else (number + slot['C']) % (1 << bits)
    return shown


with subtest('The table of the description'):
    entity = Entity(Counter(4))
    shown: list[tuple[int, bool]] = []
    row = [(1, 0), (0, 0), (1, 0), (0, 0), (0, 1), (0, 0), (1, 1), (0, 0), *[(1, 0)] * 16, (0, 0)]
    for c, r in row:
        entity.input.update({'C': bool(c), 'R': bool(r)})
        entity.logic()
        shown.append((sum(entity.output[f'Q{bit}'] << bit for bit in range(4)), entity.output['Carry']))
    is_deeply_ok([number for number, _ in shown[:8]], [0, 1, 1, 2, 2, 0, 0, 0], 'the numbers')
    is_deeply_ok(shown[-3:], [(14, False), (15, False), (0, True)], 'the carry comes with the 0')

with subtest('A long row of signals'):
    rng = random.Random(1)
    for bits, often, rare in ((3, 0.6, 0.1), (4, 0.9, 0.02), (8, 0.95, 0), (16, 0.9, 0.005)):
        for variant, period in enumerate(PERIODS):
            shape = Entity(Counter(bits)).element.variants[variant]
            slots: list[Inputs] = [{'C': rng.random() < often, 'R': rng.random() < rare} for _ in range(320)]
            last = (len(slots) - 1) * period + max(shape.delay.values())
            fired = bench(shape, slots, period, last, fastest).fired

            def there(
                name: str,
                place: int,
                fired: dict[str, list[int]] = fired,
                delay: dict[str, int] = shape.delay,
                period: int = period,
            ) -> bool:
                return place * period + delay[name] in fired[name]

            found = [
                (sum(there(f'Q{bit}', place) << bit for bit in range(bits)), there('Carry', place))
                for place in range(len(slots))
            ]
            is_deeply_ok(found, count(slots, bits), f'{bits} bits, period {period}')

with subtest('Two in a row'):
    # The higher bits change one period later than the lower ones.
    circuit = Circuit('Chain', period=6)
    low, high = circuit.add(Counter(2), at=(20, 0)), circuit.add(Counter(2), at=(110, 0))
    clear = circuit.add_input('R', at=(0, 0))
    circuit.add_input('C', at=(0, 30)) >> low.C
    clear >> low.R
    clear >> high.R
    low.Carry >> high.C
    for number, (counter, bit) in enumerate(((low, 0), (low, 1), (high, 0), (high, 1))):
        counter.ports[f'Q{bit}'] >> circuit.add_output(
            f'Q{number}', at=(counter.ports[f'Q{bit}'].at[0], 60), facing='S'
        )
    circuit.input['R'] = False
    numbers: list[int] = []
    for _ in range(18):
        for c in (True, False, False):
            circuit.input['C'] = c
            circuit.logic()
        numbers.append(sum(circuit.output[f'Q{bit}'] << bit for bit in range(4)))
    is_deeply_ok(numbers, [*range(1, 16), 0, 1, 2], 'a counter of 4 bits')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the cells in {name}')

with subtest('Without R'):
    circuit = Circuit('Alone')
    counter = circuit.add(Counter(2))
    circuit.ground(counter.R)
    circuit.add_input('C') >> counter.C
    for name in ('Q0', 'Q1', 'Carry'):
        counter.ports[name] >> circuit.add_output(name, facing='S' if name != 'Carry' else 'E')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'R on the ground in {name}')

with subtest('Wrong'):
    throws_ok(lambda: Counter(1), re.compile('2 to 16 bits, not 1'), 'a single bit')
    throws_ok(lambda: Counter(17), re.compile('2 to 16 bits, not 17'), 'too many')

done_testing()
