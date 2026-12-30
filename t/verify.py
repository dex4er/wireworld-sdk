from itertools import pairwise

from Pyjo.Test import *

from wireworld import Entity, Grid
from wireworld.element import Variant, parse_variant
from wireworld.golly import bgolly_engine, find_bgolly
from wireworld.library import Xor
from wireworld.verify import (
    Engine,
    Inputs,
    Logic,
    Outputs,
    VerifyError,
    combinations,
    find_period,
    probe,
    stimulus,
    verify,
)

xor = Entity(Xor).element.variants[0]

# Looks like a XOR, but single signals die in it and a pair of them starts an oscillator.
BROKEN = """\
++A++++
+#####+
+#+###Y
+#####+
++B++++
"""


def logic(inputs: Inputs) -> Outputs:
    return {'Y': inputs['A'] != inputs['B']}


def error(shape: Variant, logic: Logic, period: int, engine: Engine = Grid.run) -> str | None:
    try:
        verify(shape, logic, period, engine)
    except VerifyError as e:
        return str(e)
    return None


with subtest('Stimulus'):
    slots = [tuple(slot.values()) for slot in stimulus(xor)]
    every = [tuple(inputs.values()) for inputs in combinations(xor)]
    is_deeply_ok(set(pairwise(slots)), {(a, b) for a in every for b in every}, 'all transitions')

with subtest('Stimulus of many inputs'):
    for count, name in ((5, 'all combinations of 5'), (12, 'a sample of 12')):
        names = 'ABCDEFGHIJKL'[:count]
        diagram = '\n'.join(f'{name}#' for name in names)
        ports = {'in': {name: {'facing': 'W'} for name in names}}
        many = parse_variant({'diagram': diagram, 'ports': ports})
        slots = [tuple(slot.values()) for slot in stimulus(many)]
        is_ok(len(slots), 256, name)
        ok(len(set(slots)) == 32 or count > 5, 'each one is there')
        ok(slots == [tuple(slot.values()) for slot in stimulus(many)], 'the same each time')

with subtest('Xor in each orientation'):
    for name, shape in xor.orientations():
        for period in range(5, 9):
            is_ok(error(shape, logic, period), None, f'{name}, period {period}')

with subtest('Failures are detected'):
    ports = {'in': ['A', 'B'], 'out': ['Y']}
    broken = parse_variant({'diagram': BROKEN, 'ports': ports, 'delay': 4})
    like_ok(error(broken, logic, 6), r'unexpected signal', 'wrong shape')
    ok(error(xor, logic, 4), 'too short period')

with subtest('Measurement'):
    found = probe(xor)
    is_deeply_ok(found.delay, {'Y': 4}, 'delay')
    is_ok(found.period, 5, 'period')
    is_ok(find_period(xor, logic), 5, 'period with the logic')
    ok(all(outputs == logic(inputs) for inputs, outputs in found.table), 'truth table')

with subtest('Element without inputs'):
    ports = {'out': ['Y']}
    diagram = '.@##..\n*...#Y\n.###..'
    clock = parse_variant({'diagram': diagram, 'ports': ports, 'delay': 4, 'period': 8})
    is_ok(error(clock, lambda _: {'Y': True}, 8), None, 'clock of period 8')
    ok(error(clock, lambda _: {'Y': True}, 9), 'other period')

with subtest('Xor in bgolly'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    is_ok(error(xor, logic, 5, bgolly_engine), None, 'works')
    ok(error(xor, logic, 4, bgolly_engine), 'too short period')

done_testing()
