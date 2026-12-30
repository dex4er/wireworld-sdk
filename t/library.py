import re
from itertools import product

from Pyjo.Test import *

from wireworld import Circuit, CircuitError, Entity, Period
from wireworld.golly import find_bgolly
from wireworld.library import Clock, Delay, Nand, Nor, Or, Xor
from wireworld.project import find_element
from wireworld.verify import ENGINES, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('Definitions'):
    for kind in (Nand, Nor, Or, Xor):
        name = kind.__name__
        is_ok(find_element(name), kind, f'{name} is found by its name')
        for variant, engine in product(range(len(Entity(kind).element.variants)), engines):
            check_entity(lambda: Entity(kind), variant, ENGINES[engine])
            pass_ok(f'{name}, variant {variant} in {engine}')
    throws_ok(lambda: find_element('Delay'), re.compile('Delay is not .* as Nand'), 'one that needs a parameter')

with subtest('Tables of truth'):
    for gate, table in (
        (Nand, [True, True, True, False]),
        (Nor, [True, False, False, False]),
        (Or, [False, True, True, True]),
        (Xor, [False, True, True, False]),
    ):
        entity = Entity(gate)
        found: list[bool] = []
        for a, b in product((False, True), repeat=2):
            entity.input.update(A=a, B=b)
            entity.logic()
            found.append(entity.output['Y'])
        is_deeply_ok(found, table, gate.__name__)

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

    def exclusive() -> Circuit:
        """A xor B of four gates."""
        circuit = Circuit('Exclusive')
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
    gate, xor = circuit.add(Nand), circuit.add(Xor, variant=0)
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

    def mixed() -> Circuit:
        """A and B, of one gate of each kind."""
        circuit = Circuit('Mixed')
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

    def crossed() -> Circuit:
        """The signals of A and B change places, without wires that cross."""
        circuit = Circuit('Crossed', period=4)
        a, b = circuit.add_input('A'), circuit.add_input('B')
        middle, upper, lower = (circuit.add(Xor) for _ in range(3))
        for source, port in (
            (a, middle.A),
            (b, middle.B),
            (a, upper.A),
            (middle.Y, upper.B),
            (middle.Y, lower.A),
            (b, lower.B),
        ):
            source >> port
        upper.Y >> circuit.add_output('Y')
        lower.Y >> circuit.add_output('Z')
        return circuit

    for make, period in ((fed, Period(4, 4)), (crossed, Period(3))):
        is_ok(make().element.variants[0].period, period, f'period of {make.__name__}')
        for engine in engines:
            check_entity(make, engine=ENGINES[engine])
            pass_ok(f'{make.__name__} in {engine}')
    circuit = crossed()
    for a, b in product((False, True), repeat=2):
        circuit.input.update(A=a, B=b)
        circuit.logic()
        is_deeply_ok(dict(circuit.output), {'Y': b, 'Z': a}, f'crossing of {a} and {b}')

done_testing()
