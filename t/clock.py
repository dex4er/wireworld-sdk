import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity, Period
from wirematrix.golly import bgolly_engine, find_bgolly
from wirematrix.library import Clock, Xor
from wirematrix.library.basic.clock import ring
from wirematrix.verify import Engine, check_entity
from wirematrix.wire import touches_itself

with subtest('Loop'):
    for length in (4, *range(6, 40)):
        cells = ring(length)
        is_ok(len(cells), length, f'{length} cells')
        # Without one of its cells, a loop is a wire.
        ok(not any(touches_itself(cells[i + 1 :] + cells[:i]) for i in range(length)), 'does not touch itself')

with subtest('Periods and phases'):
    for period in range(3, 13):
        for first in range(period):
            shape = Clock(period, first).element.variants[0]
            is_deeply_ok(
                (shape.period, shape.delay), (Period(period, period), {'Y': first}), f'clock of {period}, {first}'
            )
            check_entity(lambda: Entity(Clock(period, first)))
    pass_ok('WireWorld does the same')

with subtest('In Golly'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    for period in (3, 4, 5, 6, 7, 20):
        check_entity(lambda: Entity(Clock(period)), engine=bgolly_engine)
    pass_ok('works')

with subtest('Wrong clocks'):
    throws_ok(lambda: Clock(2), re.compile('at least 3'), 'too fast')
    throws_ok(lambda: Clock(8, first=8), re.compile('from 0 to 7'), 'a phase that is not there')

with subtest('With a pace'):
    for period, first, pace in ((48, 0, 4), (48, 20, 4), (96, 0, 6), (96, 84, 6), (768, 36, 6)):
        shape = Clock(period, first, pace).element.variants[0]
        is_deeply_ok(shape.period, Period(pace, pace), f'{period} with a pace of {pace}: the period is the pace')
        ok(max(shape.width, shape.height) < period // 2, 'the loop is folded')
        check_entity(lambda: Entity(Clock(period, first, pace)))
        if find_bgolly():
            check_entity(lambda: Entity(Clock(period, first, pace)), engine=bgolly_engine)
        pass_ok('WireWorld does the same')
        circuit = Circuit('Ticks')
        circuit.add(Clock(period, first, pace)).Y >> circuit.add_output('Y')
        delay = circuit.element.variants[0].delay['Y']
        simulation = circuit.simulate()
        simulation.run(delay + first + 2 * period)
        ticks = [delay + first + number * period for number in range(3)]
        is_deeply_ok(simulation.history, {'Y': ticks}, f'the first tick after {first}')
    throws_ok(lambda: Clock(50, pace=6), re.compile('multiples of the pace'), 'a period that is not a multiple')
    throws_ok(lambda: Clock(48, first=3, pace=6), re.compile('multiples of the pace'), 'nor the start')
    throws_ok(lambda: Clock(48, first=48, pace=6), re.compile('from 0 to 47'), 'a phase that is not there')

with subtest('With a gate'):
    # A signal of the clock comes through unless there is one on A.
    def inverter(period: int, first: int = 0) -> Circuit:
        circuit = Circuit('Inverter')
        xor = circuit.add(Xor)
        circuit.add_input('A') >> xor.A
        circuit.add(Clock(period, first)).Y >> xor.B
        xor.Y >> circuit.add_output('Y')
        return circuit

    engines: list[Engine] = [bgolly_engine] if find_bgolly() else []
    for period, first in ((5, 0), (8, 0), (8, 3), (12, 11)):
        check_entity(lambda: inverter(period, first))
        for engine in engines:
            check_entity(lambda: inverter(period, first), engine=engine)
        pass_ok(f'an inverter of {period}, {first}')

    simulation = inverter(8).simulate()
    delay = inverter(8).element.variants[0].delay['Y']
    simulation.send('A', at=8)
    simulation.run(delay + 24)
    is_deeply_ok(simulation.history, {'Y': [delay, delay + 16, delay + 24]}, 'one signal is missing')

done_testing()
