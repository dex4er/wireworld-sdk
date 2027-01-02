import random

from Pyjo.Test import *

from wirematrix import Circuit, Entity, Period
from wirematrix.golly import find_bgolly
from wirematrix.library import FlipFlopJK
from wirematrix.verify import ENGINES, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('Logic'):
    flip_flop = Entity(FlipFlopJK)
    states: list[int] = []
    # Nothing, set twice, kept, cleared twice, kept, turned over three times.
    for j, k in ((0, 0), (1, 0), (1, 0), (0, 0), (0, 1), (0, 1), (0, 0), (1, 1), (1, 1), (1, 1), (0, 0)):
        flip_flop.input.update(J=bool(j), K=bool(k))
        flip_flop.logic()
        states.append(int(flip_flop.output['Q']))
    is_deeply_ok(states, [0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 1], 'the new state is there one period later')

with subtest('Cells'):
    is_deeply_ok(
        [shape.period for shape in Entity(FlipFlopJK).element.variants], [Period(4, 4), Period(6, 6)], 'periods'
    )
    # Longer than the check, with signals that follow at once and after long pauses.
    rng = random.Random(3)
    signals: list[dict[str, bool]] = []
    for slot in range(240):
        often = 0.5 if slot < 120 else 0.1
        signals.append({'J': rng.random() < often, 'K': rng.random() < often})
    for number, period in enumerate((4, 6)):
        flip_flop = Entity(FlipFlopJK)
        shape = flip_flop.element.variants[number]
        expected: list[int] = []
        for slot, inputs in enumerate(signals):
            flip_flop.input.update(inputs)
            flip_flop.logic()
            if flip_flop.output['Q']:
                expected.append(slot * period + shape.delay['Q'])
        end = (len(signals) - 1) * period + shape.delay['Q']
        for name, engine in engines.items():
            fired = bench(shape, signals, period, end, engine).fired
            is_deeply_ok(fired['Q'], expected, f'many signals, {period} apart, in {name}')

with subtest('Circuit'):

    def halves(period: int) -> Circuit:
        """A signal on both inputs, so it is on every other time."""
        circuit = Circuit('Halves', period=period)
        tick = circuit.add_input('T')
        flip_flop = circuit.add(FlipFlopJK)
        tick >> flip_flop.J
        tick >> flip_flop.K
        flip_flop.Q >> circuit.add_output('Q')
        return circuit

    for number, period in enumerate((4, 6)):
        circuit = halves(period)
        for name, engine in engines.items():
            check_entity(lambda circuit=circuit: circuit, engine=engine)
            pass_ok(f'with {period} in {name}')
        ok(
            circuit.parts[0].variant == FlipFlopJK.shapes[number].variant(['J', 'K'], ['Q']),
            f'the shape for {period} is chosen',
        )

done_testing()
