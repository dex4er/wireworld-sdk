from itertools import pairwise

from Pyjo.Test import *

from wirematrix import Entity, Grid, Shape, Variant
from wirematrix.golly import bgolly_engine, find_bgolly
from wirematrix.library import FlipFlopRS, Xor
from wirematrix.verify import (
    Engine,
    Inputs,
    Logic,
    Outputs,
    VerifyError,
    check_entity,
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
        many = Shape(diagram, delay={}, facing=dict.fromkeys(names, 'W')).variant(list(names), [])
        slots = [tuple(slot.values()) for slot in stimulus(many)]
        is_ok(len(slots), 256, name)
        ok(len(set(slots)) == 32 or count > 5, 'each one is there')
        ok(slots == [tuple(slot.values()) for slot in stimulus(many)], 'the same each time')

with subtest('Xor in each orientation'):
    for name, shape in xor.orientations():
        for period in range(5, 9):
            is_ok(error(shape, logic, period), None, f'{name}, period {period}')

with subtest('Failures are detected'):
    broken = Shape(BROKEN, delay=4).variant(['A', 'B'], ['Y'])
    like_ok(error(broken, logic, 6), r'unexpected signal', 'wrong shape')
    ok(error(xor, logic, 4), 'too short period')

with subtest('Memory'):

    class Forgetful(FlipFlopRS):
        """It keeps its state for one slot only."""

        def __init__(self) -> None:
            self.age = 0

        def logic(self) -> None:
            self.age = 0 if self.S else self.age + 1
            self.Q = self.age < 2 and not self.R

    for variant in range(2):
        check_entity(lambda: Entity(FlipFlopRS), variant)
        pass_ok(f'variant {variant} keeps its state')
        throws_ok(lambda: check_entity(lambda: Entity(Forgetful), variant), VerifyError, 'another one does not')

with subtest('Measurement'):
    found = probe(xor)
    is_deeply_ok(found.delay, {'Y': 4}, 'delay')
    is_ok(found.period, 5, 'period')
    is_ok(find_period(xor, logic), 5, 'period with the logic')
    ok(all(outputs == logic(inputs) for inputs, outputs in found.table), 'truth table')

with subtest('Element without inputs'):
    clock = Shape('.@##..\n*...#Y\n.###..', delay=4, period=8).variant([], ['Y'])
    is_ok(error(clock, lambda _: {'Y': True}, 8), None, 'clock of period 8')
    ok(error(clock, lambda _: {'Y': True}, 9), 'other period')

with subtest('Xor in bgolly'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    is_ok(error(xor, logic, 5, bgolly_engine), None, 'works')
    ok(error(xor, logic, 4, bgolly_engine), 'too short period')

done_testing()
