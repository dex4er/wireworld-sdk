import random
import re
from itertools import product

from Pyjo.Test import *

from wirematrix import CONDUCTOR, HEAD, TAIL, Circuit, CircuitError, Entity, Grid, Period
from wirematrix.golly import find_bgolly
from wirematrix.library import (
    Alarm,
    And,
    Clock,
    Cross,
    CrossAnd,
    Decoder,
    Delay,
    Demultiplexer,
    Doubler,
    FlipFlopD,
    FlipFlopJK,
    FlipFlopRS,
    FlipFlopT,
    Imply,
    Lamp,
    Multiplexer,
    Nand,
    Nimply,
    Nor,
    Not,
    NotAllEqual,
    Or,
    PixelDisplay,
    PriorityEncoder,
    SerialAdder,
    SerialComparator,
    SerialSubtractor,
    SevenSegment,
    SevenSegmentDecoder,
    Xnor,
    Xor,
)
from wirematrix.project import find_element
from wirematrix.verify import ENGINES, bench, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('Definitions'):
    for kind in (
        Alarm,
        And,
        Cross,
        CrossAnd,
        Decoder,
        Demultiplexer,
        Doubler,
        FlipFlopD,
        FlipFlopJK,
        FlipFlopRS,
        FlipFlopT,
        Imply,
        Lamp,
        Multiplexer,
        Alarm,
        Nand,
        Nimply,
        Nor,
        Not,
        NotAllEqual,
        Or,
        PixelDisplay,
        PriorityEncoder,
        SerialAdder,
        SerialComparator,
        SerialSubtractor,
        SevenSegment,
        SevenSegmentDecoder,
        Xnor,
        Xor,
    ):
        name = kind.__name__
        is_ok(find_element(name), kind, f'{name} is found by its name')
        for variant, engine in product(range(len(Entity(kind).element.variants)), engines):
            check_entity(lambda: Entity(kind), variant, ENGINES[engine])
            pass_ok(f'{name}, variant {variant} in {engine}')
    throws_ok(lambda: find_element('Delay'), re.compile('Delay is not .* as .*Nand'), 'one that needs a parameter')

with subtest('Tables of truth'):
    for gate, table in (
        (And, [False, False, False, True]),
        (Imply, [True, True, False, True]),
        (Nimply, [False, False, True, False]),
        (CrossAnd, [False, False, False, True]),
        (Nand, [True, True, True, False]),
        (Nor, [True, False, False, False]),
        (Or, [False, True, True, True]),
        (Xnor, [True, False, False, True]),
        (Xor, [False, True, True, False]),
    ):
        entity = Entity(gate)
        found: list[bool] = []
        for a, b in product((False, True), repeat=2):
            entity.input.update(A=a, B=b)
            entity.logic()
            found.append(entity.output['Y'])
        is_deeply_ok(found, table, gate.__name__)
    entity = Entity(Not)
    for a in (False, True):
        entity.input['A'] = a
        entity.logic()
        is_ok(entity.output['Y'], not a, f'Not of {a}')

with subtest('Multiplexer'):
    entity = Entity(Multiplexer)
    for select, a, b in product((False, True), repeat=3):
        entity.input.update(A=a, B=b, S=select)
        entity.logic()
        is_ok(entity.output['Y'], b if select else a, f'S={select:d} A={a:d} B={b:d}')

with subtest('NotAllEqual'):
    entity = Entity(NotAllEqual)
    for a, b, c in product((False, True), repeat=3):
        entity.input.update(A=a, B=b, C=c)
        entity.logic()
        is_ok(entity.output['Y'], a + b + c in (1, 2), f'A={a:d} B={b:d} C={c:d}')

with subtest('Demultiplexer'):
    entity = Entity(Demultiplexer)
    for select, a in product((False, True), repeat=2):
        entity.input.update(A=a, S=select)
        entity.logic()
        is_deeply_ok(dict(entity.output), {'Y': a and not select, 'Z': a and select}, f'S={select:d} A={a:d}')

with subtest('Decoder'):
    entity = Entity(Decoder)
    for enable, number in product((False, True), range(4)):
        entity.input.update(E=enable, A1=bool(number & 2), A0=bool(number & 1))
        entity.logic()
        wanted = {f'Y{place}': enable and place == number for place in range(4)}
        is_deeply_ok(dict(entity.output), wanted, f'E={enable:d} number {number}')

with subtest('PriorityEncoder'):
    entity = Entity(PriorityEncoder)
    for calls in product((False, True), repeat=4):
        entity.input.update({f'D{place}': on for place, on in enumerate(calls)})
        entity.logic()
        highest = max((place for place, on in enumerate(calls) if on), default=0)
        wanted = {'A0': bool(highest & 1), 'A1': bool(highest & 2), 'V': any(calls)}
        is_deeply_ok(dict(entity.output), wanted, f'D0 to D3 are {"".join(f"{on:d}" for on in calls)}')
    for shape, period in zip(entity.element.variants, (5, 4), strict=True):
        ok(period in (shape.period or ()) and not shape.clocked, f'a shape for {period}, without a clock')

with subtest('Alarm'):
    shape = Entity(Alarm).element.variants[0]
    row = shape.ports['A'].at[1]

    def lit(*signals: int) -> bool:
        """Whether an electron is in the ring long after signals that come so many generations from the start."""
        grid = Grid(shape.cells)
        grid.update({(x, row): CONDUCTOR for x in range(-max(signals, default=0) - 2, shape.width + 5)})
        for signal in signals:
            grid[-signal, row], grid[-signal - 1, row] = HEAD, TAIL
        after = grid.run(max(signals, default=0) + 100)
        return any(state == HEAD for (_, y), state in after.items() if y > row)

    is_ok(lit(), False, 'dark without a signal')
    is_ok(lit(0), True, 'lit after one')
    dark = [gaps for gaps in product(range(3, 16), repeat=2) if not lit(0, gaps[0], sum(gaps))]
    is_deeply_ok(dark, [], 'the next ones do not put it out, whenever they come')

    for rings in (2, 3, 6):
        for engine in engines:
            check_entity(lambda: Entity(Alarm(rings)), engine=ENGINES[engine])
            pass_ok(f'{rings} rings in {engine}')
        shape = Entity(Alarm(rings)).element.variants[0]
        ok(not {HEAD, TAIL} & {*shape.cells.values()}, 'dark at first')
        grid = Grid(shape.cells)
        grid[1, 1], grid[0, 1] = HEAD, TAIL
        inside = [state for (_, y), state in grid.run(2000).items() if y > 10]
        ok(sum(state != CONDUCTOR for state in inside) > len(inside) / 3, 'the large ones fill up after one signal')
    throws_ok(lambda: Alarm(0), re.compile('at least 1 ring'), 'no rings')

with subtest('Lamp'):
    for rings, generations in ((1, 10), (2, 29), (3, 58), (5, 146)):
        shape = Entity(Lamp(rings)).element.variants[0]
        for engine in engines:
            check_entity(lambda: Entity(Lamp(rings)), engine=ENGINES[engine])
            pass_ok(f'{rings} rings in {engine}')

        def glow(signals: int, period: int, time: int) -> list[bool]:
            """Whether an electron is in the rings, in each generation."""
            grid = Grid(shape.cells)
            grid.update({(-x, 1): CONDUCTOR for x in range(1, signals * period + 2)})
            for number in range(signals):
                grid[-number * period, 1], grid[-number * period - 1, 1] = HEAD, TAIL
            seen: list[bool] = []
            for _ in range(time):
                seen.append(any(state == HEAD for (_, y), state in grid.items() if y > 1))
                grid = grid.run(1)
            return seen

        is_ok(sum(glow(1, 6, 200)), generations, f'{rings} rings: the time after one signal')
        first = glow(1, 6, 200).index(True)
        for period in (4, 6):
            on = glow(10, period, 300)
            ok(all(on[first : first + 9 * period + generations]), f'{rings} rings: lit by signals {period} apart')
            ok(not any(on[first + 9 * period + generations :]), 'and dark after them')
    throws_ok(lambda: Lamp(0), re.compile('at least 1 ring'), 'no rings')

with subtest('Or in circuits'):

    def either() -> Circuit:
        """A or B or C, with the result on two outputs."""
        circuit = Circuit('Either')
        first, second = circuit.add(Or), circuit.add(Or)
        for name, port in (('A', first.A), ('B', first.B), ('C', second.B)):
            circuit.add_input(name) >> port
        first.Y >> second.A
        for name in 'YZ':
            second.Y >> circuit.add_output(name)
        return circuit

    def echo() -> Circuit:
        """Two signals for each one."""
        circuit = Circuit('Echo')
        gate, delay = circuit.add(Or), circuit.add(Delay(9))
        source = circuit.add_input('A')
        source >> gate.A
        source >> delay.A
        delay.Y >> gate.B
        gate.Y >> circuit.add_output('Y')
        return circuit

    is_ok(either().element.variants[0].period, Period(3), 'as fast as a wire')
    for make in (either, echo):
        for engine in engines:
            check_entity(make, engine=ENGINES[engine])
            pass_ok(f'{make.__name__} in {engine}')

with subtest('Nand in circuits'):

    def inverter() -> Circuit:
        """One signal on both inputs."""
        circuit = Circuit('Inverter')
        gate, source = circuit.add(Nand), circuit.add_input('A')
        source >> gate.A
        source >> gate.B
        gate.Y >> circuit.add_output('Y')
        return circuit

    def exclusive(period: int | None = None) -> Circuit:
        """A xor B of four gates."""
        circuit = Circuit('Exclusive', period=period)
        a, b = circuit.add_input('A'), circuit.add_input('B')
        first, upper, lower, last = (circuit.add(Nand) for _ in range(4))
        for source, port in (
            (a, first.A),
            (b, first.B),
            (a, upper.A),
            (first.Y, upper.B),
            (first.Y, lower.A),
            (b, lower.B),
            (upper.Y, last.A),
            (lower.Y, last.B),
        ):
            source >> port
        last.Y >> circuit.add_output('Y')
        return circuit

    def nested() -> Circuit:
        """The inverter as an element, turned, behind a wire that is not a multiple of the period."""
        circuit = Circuit('Nested')
        delay, inner = circuit.add(Delay(7)), circuit.add(inverter(), orientation='m180')
        circuit.add_input('A') >> delay.A
        delay.Y >> inner.A
        inner.Y >> circuit.add_output('Y')
        return circuit

    def gated() -> Circuit:
        """A clock that A stops, slower than the one of the gate."""
        circuit = Circuit('Gated')
        clock, gate = circuit.add(Clock(8, first=3)), circuit.add(Nand)
        circuit.add_input('A') >> gate.A
        clock.Y >> gate.B
        gate.Y >> circuit.add_output('Y')
        return circuit

    def slower() -> Circuit:
        """not ((A xor B) and C), with a gate that has to be faster than by default."""
        circuit = Circuit('Slower')
        xor, gate = circuit.add(Xor), circuit.add(Nand)
        for name, port in (('A', xor.A), ('B', xor.B), ('C', gate.B)):
            circuit.add_input(name) >> port
        xor.Y >> gate.A
        gate.Y >> circuit.add_output('Y')
        return circuit

    for make in (inverter, exclusive, nested, gated, slower):
        for engine in engines:
            check_entity(make, engine=ENGINES[engine])
            pass_ok(f'{make.__name__} in {engine}')
    periods = [make().element.variants[0].period for make in (inverter, exclusive, slower)]
    is_deeply_ok(periods, [Period(4, 4)] * 3, 'periods are the one of the clock')

    delay = inverter().element.variants[0].delay['Y']
    simulation = inverter().simulate()
    simulation.send('A', at=8)
    simulation.run(delay + 20)
    late = [time for time in simulation.history['Y'] if time >= delay]
    is_deeply_ok(late, [delay + time for time in (0, 4, 12, 16, 20)], 'one signal less')

    simulation = inverter().simulate()
    simulation.send('A', at=6)
    throws_ok(lambda: simulation.run(delay), re.compile('Nand .*not a multiple of 4'), 'signal at a wrong time')

    circuit = Circuit('Fast')
    gate, xor = circuit.add(Nand, variant=0), circuit.add(Xor, variant=0)
    for name, port in (('A', gate.A), ('B', gate.B), ('C', xor.B)):
        circuit.add_input(name) >> port
    gate.Y >> xor.A
    xor.Y >> circuit.add_output('Y')
    wanted = re.compile(r'Xor gets signals 4 generations apart, but it works with 5\+')
    throws_ok(lambda: circuit.element, CircuitError, 'class')
    throws_ok(lambda: circuit.element, wanted, 'an element slower than the clock before it')

with subtest('Nor in circuits'):

    def both() -> Circuit:
        """A and B, of three gates."""
        circuit = Circuit('Both')
        last = circuit.add(Nor)
        for name, port in (('A', last.A), ('B', last.B)):
            gate, source = circuit.add(Nor), circuit.add_input(name)
            source >> gate.A
            source >> gate.B
            gate.Y >> port
        last.Y >> circuit.add_output('Y')
        return circuit

    def mixed(period: int | None = None) -> Circuit:
        """A and B, of one gate of each kind."""
        circuit = Circuit('Mixed', period=period)
        first, last = circuit.add(Nand), circuit.add(Nor)
        for name, port in (('A', first.A), ('B', first.B)):
            circuit.add_input(name) >> port
        first.Y >> last.A
        first.Y >> last.B
        last.Y >> circuit.add_output('Y')
        return circuit

    for make in (both, mixed):
        circuit = make()
        found = []
        for a, b in product((False, True), repeat=2):
            circuit.input.update(A=a, B=b)
            circuit.logic()
            found.append(circuit.output['Y'])
        is_deeply_ok(found, [False, False, False, True], f'{make.__name__} is an and')
        for engine in engines:
            check_entity(make, engine=ENGINES[engine])
            pass_ok(f'{make.__name__} in {engine}')

with subtest('Gates with the clock of 6 in circuits'):

    def small() -> Circuit:
        """not A xor (A and B), where the shapes for 5 and more are enough."""
        circuit = Circuit('Small', period=6)
        gate, both, last = circuit.add(Not), circuit.add(And), circuit.add(Xor)
        a, b = circuit.add_input('A'), circuit.add_input('B')
        a >> gate.A
        a >> both.A
        b >> both.B
        gate.Y >> last.A
        both.Y >> last.B
        last.Y >> circuit.add_output('Y')
        return circuit

    circuit = small()
    is_ok(circuit.element.variants[0].period, Period(6, 6), 'period')
    is_deeply_ok(
        [part.variant.period for part in circuit.parts],
        [Period(6, 6), Period(5), Period(5)],
        'small shapes of the others',
    )
    for name, make in (('exclusive', lambda: exclusive(6)), ('mixed', lambda: mixed(6)), ('small', small)):
        for engine in engines:
            check_entity(make, engine=ENGINES[engine])
            pass_ok(f'{name} in {engine}')

with subtest('FlipFlopRS'):
    entity = Entity(FlipFlopRS)
    states: list[bool] = []
    for signals in ('', 'S', '', '', 'S', 'R', '', 'R', 'S', '', 'SR', '', 'SR'):
        entity.input.update({name: name in signals for name in 'SR'})
        entity.logic()
        states.append(entity.output['Q'])
    is_deeply_ok([int(on) for on in states], [0, 1, 1, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0], 'logic')

    def kept(period: int | None = None) -> Circuit:
        """It alone, with wires."""
        circuit = Circuit('Kept', period=period)
        latch = circuit.add(FlipFlopRS)
        for name in 'SR':
            circuit.add_input(name) >> latch.ports[name]
        latch.Q >> circuit.add_output('Q')
        return circuit

    def guarded(period: int) -> Circuit:
        """A and B together set it, and it is cleared when C does not come."""
        circuit = Circuit('Guarded', period=period)
        both, missing, latch = (circuit.add(kind) for kind in (And, Not, FlipFlopRS))
        for name, port in (('A', both.A), ('B', both.B), ('C', missing.A)):
            circuit.add_input(name) >> port
        both.Y >> latch.S
        missing.Y >> latch.R
        latch.Q >> circuit.add_output('Q')
        return circuit

    is_ok(kept().element.variants[0].period, Period(4, 4), 'the faster one by default')
    for period in (4, 6):
        ok(kept(period).element.variants[0].clocked, f'a circuit with it works in each period of {period}')
        for engine in engines:
            check_entity(lambda: kept(period), engine=ENGINES[engine])
            pass_ok(f'works with {period} in {engine}')
            check_entity(lambda: guarded(period), engine=ENGINES[engine])
            pass_ok(f'after gates with {period} in {engine}')

    # Longer than the check, with many ways to come to each state.
    rng = random.Random(1)
    for period in (4, 6):
        circuit = kept(period)
        shape = circuit.element.variants[0]
        slots = [(rng.random() < 0.3, rng.random() < 0.3) for _ in range(150)]
        entity = Entity(FlipFlopRS)
        expected: list[int] = []
        simulation = circuit.simulate()
        for number, (s, r) in enumerate(slots):
            entity.input.update(S=s, R=r)
            entity.logic()
            if entity.output['Q']:
                expected.append(number * period + shape.delay['Q'])
            simulation.send(*(name for name, on in (('S', s), ('R', r)) if on), at=number * period)
        end = (len(slots) - 1) * period + shape.delay['Q']
        simulation.run(end)
        is_deeply_ok(simulation.history['Q'], expected, f'the model of many signals, {period} apart')
        fired = bench(shape, [{'S': s, 'R': r} for s, r in slots], period, end, ENGINES['wireworld']).fired
        is_deeply_ok(fired['Q'], expected, 'and the cells')

    circuit = kept(6)
    circuit.input['S'] = True
    circuit.logic()
    circuit.input['S'] = False
    is_deeply_ok(circuit.simulate().run(100), {'Q': False}, 'a simulation does not start with the state of logic()')

with subtest('FlipFlopD'):
    entity = Entity(FlipFlopD)
    states = []
    for signals in ('', 'D', 'DC', '', 'D', 'C', '', 'DC', 'DC', 'C', ''):
        entity.input.update({name: name in signals for name in 'DC'})
        entity.logic()
        states.append(entity.output['Q'])
    is_deeply_ok([int(on) for on in states], [0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 0], 'the new bit is there one period later')

    def shift(period: int, bits: int = 3) -> Circuit:
        """A shift register: each one takes the bit of the one before it."""
        circuit = Circuit('Shift', period=period)
        bit, clock = circuit.add_input('D'), circuit.add_input('C')
        for _ in range(bits):
            flip_flop = circuit.add(FlipFlopD)
            bit >> flip_flop.D
            clock >> flip_flop.C
            bit = flip_flop.Q
        bit >> circuit.add_output('Q')
        return circuit

    for period in (4, 6):
        for engine in engines:
            check_entity(lambda: shift(period), engine=ENGINES[engine])
            pass_ok(f'shift register with {period} in {engine}')

    # A bit gets to the end with the fourth signal of the clock, however long the clock waits in between.
    rng = random.Random(2)
    for period in (4, 6):
        circuit = shift(period)
        shape = circuit.element.variants[0]
        slots = [(rng.random() < 0.5, rng.random() < 0.4) for _ in range(150)]
        taken = [False] * 3
        expected = []
        for number, (d, c) in enumerate(slots):
            if taken[-1]:
                expected.append(number * period + shape.delay['Q'])
            if c:
                taken = [d, *taken[:-1]]
        end = (len(slots) - 1) * period + shape.delay['Q']
        fired = bench(shape, [{'D': d, 'C': c} for d, c in slots], period, end, ENGINES['wireworld']).fired
        is_deeply_ok(fired['Q'], expected, f'many bits go through the cells, {period} apart')

with subtest('FlipFlopT'):
    entity = Entity(FlipFlopT)
    states = []
    for signal in (0, 1, 0, 0, 1, 1, 1, 0, 1, 0):
        entity.input['T'] = bool(signal)
        entity.logic()
        states.append(entity.output['Q'])
    is_deeply_ok([int(on) for on in states], [0, 0, 1, 1, 1, 0, 1, 0, 0, 1], 'the new state is there one period later')

    def halves(period: int, bits: int = 2) -> Circuit:
        """Each digit of a counter, with the carry to the next one."""
        circuit = Circuit('Halves', period=period)
        carry = circuit.add_input('T')
        for _ in range(bits):
            flip_flop, gate = circuit.add(FlipFlopT), circuit.add(And)
            carry >> flip_flop.T
            carry >> gate.A
            flip_flop.Q >> gate.B
            carry = gate.Y
        carry >> circuit.add_output('C')
        return circuit

    for period in (4, 6):
        for engine in engines:
            check_entity(lambda: halves(period), engine=ENGINES[engine])
            pass_ok(f'every fourth signal with {period} in {engine}')

    # Longer than the check, with signals that follow at once and after long pauses.
    rng = random.Random(3)
    for number, period in enumerate((4, 6)):
        shape = Entity(FlipFlopT).element.variants[number]
        signals = [rng.random() < (0.5 if slot < 100 else 0.1) for slot in range(200)]
        entity = Entity(FlipFlopT)
        expected = []
        for slot, on in enumerate(signals):
            entity.input['T'] = on
            entity.logic()
            if entity.output['Q']:
                expected.append(slot * period + shape.delay['Q'])
        end = (len(signals) - 1) * period + shape.delay['Q']
        fired = bench(shape, [{'T': on} for on in signals], period, end, ENGINES['wireworld']).fired
        is_deeply_ok(fired['Q'], expected, f'many signals, {period} apart')

with subtest('Xor for signals that follow fast, in circuits'):

    def fed() -> Circuit:
        """(A nand B) xor (C nor D), with signals in each period of the gates."""
        circuit = Circuit('Fed')
        first, second, last = circuit.add(Nand), circuit.add(Nor), circuit.add(Xor)
        for name, port in (('A', first.A), ('B', first.B), ('C', second.A), ('D', second.B)):
            circuit.add_input(name) >> port
        first.Y >> last.A
        second.Y >> last.B
        last.Y >> circuit.add_output('Y')
        return circuit

    is_ok(fed().element.variants[0].period, Period(4, 4), 'period')
    for engine in engines:
        check_entity(fed, engine=ENGINES[engine])
        pass_ok(f'works in {engine}')

done_testing()
