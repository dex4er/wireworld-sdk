import re
from dataclasses import replace

from Pyjo.File import tempdir
from Pyjo.Test import *

from wirematrix import (
    HEAD,
    TAIL,
    Circuit,
    CircuitError,
    Output,
    Shape,
    SimulationError,
)
from wirematrix.library import BitSequence, Delay, Xor
from wirematrix.render import render_entity
from wirematrix.verify import check_entity


def xor_wires(**inputs: bool) -> Circuit:
    circuit = Circuit('XorWires')
    xor = circuit.add(Xor)
    circuit.add_input('A') >> xor.A
    circuit.add_input('B') >> xor.B
    xor.Y >> circuit.add_output('Y')
    circuit.input.update({'A': False, 'B': False} | inputs)
    return circuit


class Clock:
    """An element without inputs, which has a signal every 8 generations."""

    Y: Output

    shapes = [Shape('.@##..\n*...#Y\n.###..', delay=4, period=8)]

    def logic(self) -> None:
        self.Y = True


with subtest('State after some generations'):
    simulation = xor_wires(A=True).simulate()
    is_deeply_ok(simulation.run(29), {'Y': False}, 'generation 29')
    is_deeply_ok(simulation.run(1), {'Y': True}, 'generation 30')
    is_deeply_ok(simulation.run(1), {'Y': False}, 'generation 31')
    is_deeply_ok(simulation.history, {'Y': [30]}, 'history')
    is_deeply_ok(xor_wires(A=True, B=True).simulate().run(30), {'Y': False}, 'both inputs')

with subtest('Until an output changes'):
    simulation = xor_wires(A=True).simulate()
    simulation.send('B', at=20)
    simulation.send('A', 'B', at=40)
    is_ok(simulation.run_until(Y=True), 30, 'first signal')
    is_ok(simulation.time, 30, 'it stops there')
    is_ok(simulation.run_until(5), None, 'limit')
    is_ok(simulation.time, 35, 'time after the limit')
    is_ok(simulation.run_until(), 50, 'next signal')
    is_ok(simulation.run_until(), None, 'nothing more')
    throws_ok(lambda: simulation.run_until(Z=True), re.compile('no such output: Z'), 'output')
    throws_ok(lambda: simulation.send('Z'), re.compile('no such input: Z'), 'input')
    throws_ok(lambda: simulation.send('A', at=0), re.compile('generation 0 is over'), 'past')

with subtest('Electrons on wires'):

    def started() -> Circuit:
        circuit = xor_wires()
        a, b, y = circuit.connections
        a.put(4)
        b.put(4, 9)
        y.put(12)
        return circuit

    # B alone comes after 5 generations, A and B together after 10.
    circuit = started()
    simulation = circuit.simulate()
    simulation.run(100)
    is_deeply_ok(simulation.history, {'Y': [0, 14 - 9 + 4 + 12]}, 'history of the model')
    is_ok(circuit.simulate().run_until(), 0, 'the first one is on the output at the start')
    states = list(circuit.element.variants[0].cells.values())
    is_deeply_ok((states.count(HEAD), states.count(TAIL)), (4, 4), 'whole electrons in the shape')
    check_entity(started)
    pass_ok('WireWorld does the same')
    with tempdir() as directory:
        file = render_entity(circuit, directory.child('started.txt'))
        is_ok(file.slurp('UTF-8'), circuit.element.variants[0].diagram() + '\n', 'diagram')

    circuit.connections[2].electrons = ()
    ok((circuit.simulate().run_until() or 0) > 0, 'taken away from a compiled circuit')
    throws_ok(lambda: xor_wires().connections[0].put(4, 6), re.compile('3 apart'), 'too close')
    throws_ok(lambda: xor_wires().connections[0].put(0), CircuitError, 'on the source')
    long = xor_wires()
    long.connections[0].put(15)
    throws_ok(lambda: long.element, re.compile('A >> Xor.A: no step 15'), 'behind the end')

with subtest('Signals that an element cannot take'):
    simulation = xor_wires(A=True).simulate()
    simulation.send('B', at=2)
    throws_ok(lambda: simulation.run(20), SimulationError, 'class')
    simulation = xor_wires(A=True).simulate()
    simulation.send('B', at=2)
    throws_ok(lambda: simulation.run(20), re.compile('Xor .* 14 and 16.* at least 5'), 'message')

with subtest('Nested circuit'):

    def nested() -> Circuit:
        circuit = Circuit('Nested')
        first = xor_wires()
        first.connections[1].put(3)
        inner = circuit.add(first, at=(10, 0), orientation='m180')
        for name in 'AB':
            circuit.add_input(name, at=(0, inner.ports[name].at[1])) >> inner.ports[name]
        inner.Y >> circuit.add_output('Y', at=(50, inner.Y.at[1]))
        return circuit

    is_ok(nested().simulate().run_until(), 14 - 3 + 4 + 12 + 10, 'electron of the inner one')
    check_entity(nested)
    pass_ok('WireWorld does the same')

with subtest('Word'):
    for period in (4, 6):
        circuit = Circuit('Later')
        data, late = circuit.add(BitSequence([11, 4], 10, period, width=5)), circuit.add(Delay(20))
        data.Q >> late.A
        late.Y >> circuit.add_output('Y')
        simulation = circuit.simulate()
        words = [simulation.word('Y', 5, period, number * 5 * period) for number in (0, 1, 2)]
        is_deeply_ok(words, [11, 4, 11], f'one after another, every {period} generations')
        is_ok(simulation.time, 14 * period + circuit.element.variants[0].delay['Y'], 'up to the last bit')
        is_ok(simulation.word('Y', 5, period), 11, 'an earlier one once more')
        throws_ok(lambda simulation=simulation: simulation.word('Q', 5, 6), re.compile('no such output: Q'), 'a name')

with subtest('Clock'):

    def clocked() -> Circuit:
        circuit = Circuit('Clocked')
        clock = circuit.add(Clock, at=(0, 0))
        clock.Y >> circuit.add_output('Y', at=(12, 1))
        return circuit

    simulation = clocked().simulate()
    simulation.run(40)
    is_deeply_ok(simulation.history, {'Y': [11, 19, 27, 35]}, 'endless signals')
    check_entity(clocked)
    pass_ok('WireWorld does the same')

with subtest('Element without a period'):

    class Untimed(Clock):
        shapes = [replace(Clock.shapes[0], period=None)]

    circuit = Circuit('Untimed')
    circuit.add(Untimed, at=(0, 0)).Y >> circuit.add_output('Y', at=(12, 1))
    throws_ok(circuit.simulate, re.compile('Untimed has no period'), 'message')

done_testing()
