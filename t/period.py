"""The choice of variants by the period of the signals."""

import re
from dataclasses import replace

from Pyjo.Test import *

from wireworld import Circuit, Element, Entity, Period, SimulationError
from wireworld.library import Clock, Delay, Nand, Xor
from wireworld.verify import check_entity

compact, fast = Entity(Xor).element.variants


def gate(what: type, period: int | None = None, name: str = 'Gate', variant: int | None = None) -> Circuit:
    """A gate with wires."""
    circuit = Circuit(name, period=period)
    part = circuit.add(what, variant=variant)
    for port in 'AB':
        circuit.add_input(port) >> part.ports[port]
    part.Y >> circuit.add_output('Y')
    return circuit


def chosen(circuit: Circuit) -> tuple[list[Period | None], Period | None]:
    """The periods of the elements and of the circuit."""
    period = circuit.element.variants[0].period
    return [part.variant.period for part in circuit.parts], period


with subtest('Period of a circuit'):
    is_deeply_ok(chosen(gate(Xor)), ([Period(5)], Period(5)), 'the first variant without a reason for another')
    is_deeply_ok(chosen(gate(Xor, 4)), ([Period(3)], Period(3)), 'a faster one for signals that follow faster')
    is_deeply_ok(chosen(gate(Xor, 7)), ([Period(5)], Period(5)), 'slower signals')
    is_deeply_ok(chosen(gate(Xor, variant=1)), ([Period(3)], Period(3)), 'chosen by hand')
    is_deeply_ok(chosen(gate(Nand, 8)), ([Period(4, 4)], Period(8, 8)), 'a multiple of the clock')
    throws_ok(lambda: gate(Xor, 4, variant=0).element, re.compile('4 generations apart, .* works with 5'), 'too fast')
    throws_ok(lambda: gate(Nand, 6).element, re.compile('6 generations apart, .* multiples of 4'), 'not of the clock')
    throws_ok(lambda: Circuit('Fast', period=2), re.compile('at least 3 generations'), 'too fast for a wire')
    for period in (4, 8):
        check_entity(lambda: gate(Nand, period))
        pass_ok(f'works with {period}')

with subtest('Clocks give the pace'):

    def clocked(period: int, first: type = Xor, variant: int | None = None) -> Circuit:
        """A clock into one input of a gate, and what comes out into Nand."""
        circuit = Circuit('Clocked')
        one, last = circuit.add(first, variant=variant), circuit.add(Nand)
        circuit.add_input('A') >> one.A
        circuit.add(Clock(period)).Y >> one.B
        one.Y >> last.A
        circuit.add_input('B') >> last.B
        last.Y >> circuit.add_output('Y')
        return circuit

    is_deeply_ok(chosen(clocked(4)), ([Period(3), Period(4, 4), Period(4, 4)], Period(4, 4)), 'the same')
    is_deeply_ok(chosen(clocked(8)), ([Period(5), Period(4, 4), Period(8, 8)], Period(8, 8)), 'slower clock')
    wanted = re.compile('Nand gets signals 6 generations apart|Nand gets signals 2 generations apart')
    throws_ok(lambda: clocked(6).element, wanted, 'clocks that do not go together')
    throws_ok(lambda: clocked(4, variant=0).element, re.compile('Xor gets signals 4 .* works with 5'), 'by hand')
    for period in (4, 8):
        check_entity(lambda: clocked(period))
        pass_ok(f'works with a clock of {period}')

    circuit = Circuit('Slow')
    xor, nand = circuit.add(Xor, variant=0), circuit.add(Nand)
    for name, port in (('A', xor.A), ('B', xor.B), ('C', nand.B)):
        circuit.add_input(name) >> port
    xor.Y >> nand.A
    nand.Y >> circuit.add_output('Y')
    is_ok(circuit.element.variants[0].period, Period(8, 8), 'every second slot for a slow element')

with subtest('Other ranges'):

    class Choosy:
        """A XOR for some periods, with a clock for others."""

        A: bool
        B: bool
        Y: bool

        def __init__(self) -> None:
            clocks = [replace(Entity(Nand).element.variants[0], period=Period(n, n)) for n in (7, 9)]
            self.element = Element('Choosy', [replace(compact, period=Period(5, 6)), *clocks])

        def logic(self) -> None:
            self.Y = self.A != self.B

    for period, index in ((5, 0), (6, 0), (7, 1), (9, 2), (14, 1)):
        circuit = gate(Choosy, period)
        assert circuit.element
        is_ok(circuit.parts[0].variant, circuit.parts[0].shapes[index], f'variant for {period}')
    throws_ok(lambda: gate(Choosy, 8).element, re.compile('5-6 or multiples of 7 or multiples of 9'), 'none for 8')
    is_ok(chosen(gate(Choosy, 5))[1], Period(5, 6), 'range of the circuit')

with subtest('Nested circuits'):

    def outer(period: int | None) -> Circuit:
        """A circuit made for a period, after a gate with a clock."""
        circuit = Circuit('Outer')
        first, inner = circuit.add(Nand), circuit.add(gate(Xor, period, 'Inner'))
        for name, port in (('A', first.A), ('B', first.B), ('C', inner.B)):
            circuit.add_input(name) >> port
        first.Y >> inner.A
        inner.Y >> circuit.add_output('Y')
        return circuit

    throws_ok(lambda: outer(None).element, re.compile('Inner: Xor gets signals 4 generations'), 'made for slower ones')
    check_entity(lambda: outer(4))
    pass_ok('made for the period of the gate')

with subtest('Electrons at the start'):
    circuit = Circuit('Started')
    circuit.add_input('A') >> circuit.add(Delay(9)).A
    circuit.parts[0].Y >> circuit.add_output('Y')
    circuit.connections[0].put(2)
    shape = circuit.element.variants[0]
    is_ok((shape.clocked, shape.period), (False, Period(3)), 'they do not make a clock')

    class Started:
        element = Element('Started', [shape])

        def logic(self) -> None:
            pass

    circuit = Circuit('Again')
    circuit.add_input('A') >> circuit.add(Started).A
    circuit.parts[0].Y >> circuit.add_output('Y')
    throws_ok(circuit.simulate, SimulationError, 'the model does not know where they go')

done_testing()
