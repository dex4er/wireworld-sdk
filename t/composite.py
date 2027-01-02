import re

from Pyjo.Test import *

from wirematrix import Circuit, Composite, ElementError, Entity, Input, Output, Period, Shape
from wirematrix.golly import find_bgolly
from wirematrix.library import And, Cross, Delay, Memory, Nand, Nor, Xor
from wirematrix.verify import ENGINES, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def of_nand_and_nor() -> Circuit:
    circuit = Circuit('AndOfNandAndNor')
    first, last = circuit.add(Nand), circuit.add(Nor)
    # The other way than in the class.
    for name in 'BA':
        circuit.add_input(name) >> first.ports[name]
        first.Y >> last.ports[name]
    last.Y >> circuit.add_output('Y')
    return circuit


class Both:
    A: Input
    B: Input
    Y: Output

    shapes = [Composite(of_nand_and_nor)]

    def logic(self) -> None:
        self.Y = self.A and self.B


def half_adder(period: int | None = 4) -> Circuit:
    """Both inputs go to both gates, so two wires have to cross."""
    circuit = Circuit('HalfAdder', period=period)
    a, b = circuit.add_input('A'), circuit.add_input('B')
    cross, xor, both = circuit.add(Cross), circuit.add(Xor), circuit.add(And)
    a >> xor.A
    a >> cross.A
    b >> cross.B
    b >> both.B
    cross.Z >> xor.B
    cross.Y >> both.A
    xor.Y >> circuit.add_output('Sum')
    both.Y >> circuit.add_output('Carry')
    return circuit


with subtest('Element made of others'):
    shape = Entity(Both).element.variants[0]
    is_ok(shape.period, Period(4, 4), 'period of the gates inside')
    is_deeply_ok(list(shape.inputs), ['A', 'B'], 'ports in the order of the class')
    ok(shape.clocked, 'it has a clock')
    for engine in engines:
        check_entity(lambda: Entity(Both), engine=ENGINES[engine])
        pass_ok(f'works as its logic() in {engine}')

with subtest('Half adder'):
    circuit = half_adder()
    is_ok(circuit.element.variants[0].period, Period(4), 'period')
    cross = circuit.parts[0]
    ok(cross.variant == cross.shapes[1], 'the crossing for fast signals is chosen')
    both = circuit.parts[2]
    ok(both.variant == both.shapes[1], 'and so is the gate')
    for a, b in ((False, False), (False, True), (True, False), (True, True)):
        circuit.input.update(A=a, B=b)
        circuit.logic()
        is_deeply_ok(dict(circuit.output), {'Sum': a != b, 'Carry': a and b}, f'{a:d} + {b:d}')
    for engine in engines:
        check_entity(half_adder, engine=ENGINES[engine])
        pass_ok(f'works in {engine}')

with subtest('Half adder for slower signals'):
    slow, fast = (half_adder(period).element.variants[0] for period in (None, 4))
    is_ok(slow.period, Period(5), 'period')
    ok(not slow.clocked, 'without a clock')
    ok(slow.width < fast.width and len(slow.cells) < len(fast.cells), 'smaller')
    for engine in engines:
        check_entity(lambda: half_adder(None), engine=ENGINES[engine])
        pass_ok(f'works in {engine}')

with subtest('Crossing of slow signals'):
    circuit = Circuit('Slow')
    cross = circuit.add(Cross)
    for name in 'AB':
        circuit.add_input(name) >> cross.ports[name]
    for name in 'ZY':
        cross.ports[name] >> circuit.add_output(name)
    is_ok(circuit.element.variants[0].period, Period(5), 'period')
    ok(cross.variant == cross.shapes[0], 'the small one is chosen')

with subtest('Mistakes'):

    def error(circuit: Circuit, inputs: str = 'A') -> str:
        try:
            Composite(lambda: circuit).variant(list(inputs), ['Y'])
        except ElementError as wrong:
            return str(wrong)
        return ''

    def delayed() -> Circuit:
        circuit = Circuit('Delayed')
        delay = circuit.add(Delay(9))
        circuit.add_input('A') >> delay.A
        delay.Y >> circuit.add_output('Y')
        return circuit

    is_ok(error(delayed()), '', 'without a mistake')
    like_ok(error(delayed(), 'AB'), re.escape("the ports ['A'] in place of ['A', 'B']"), 'other ports')
    started = delayed()
    started.connections[0].put(2)
    like_ok(error(started), r'electrons at the start', 'electrons on the wires')

    class Wrong:
        """A clock of 8 generations that is said to have 4."""

        Y: Output

        shapes = [Shape('.@##..\n*...#Y\n.###..', delay=4, period=4)]

        def logic(self) -> None:
            self.Y = True

    wrong = Circuit('Wrong')
    wrong.add(Wrong).Y >> wrong.add_output('Y')
    like_ok(error(wrong, ''), r'does not settle', 'an element with another period than it says')

with subtest('A loop of many periods'):

    def noted() -> Circuit:
        """A number bit by bit, which A turns over."""
        circuit = Circuit('Noted', period=6)
        number, xor = circuit.add(Memory(11, 5, 6)), circuit.add(Xor)
        circuit.add_input('A') >> xor.A
        number.Q >> xor.B
        xor.Y >> circuit.add_output('Y')
        return circuit

    shape = Composite(noted, turn=5).variant(['A'], ['Y'])
    is_ok(shape.cells.run(5 * 6), shape.cells, 'the same after a round')
    is_ok(noted().element.variants[0].cells.run(20 * 5 * 6), shape.cells, 'the bits are where they are in the circuit')
    throws_ok(
        lambda: Composite(noted).variant(['A'], ['Y']), re.compile('does not settle'), 'its length has to be told'
    )

done_testing()
