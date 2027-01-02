import re
from collections.abc import Callable
from itertools import product

from Pyjo.File import tempdir
from Pyjo.Test import *

from wirematrix import (
    HEAD,
    Circuit,
    CircuitError,
    Entity,
    Period,
    RouteError,
    TimingError,
    render_entity,
)
from wirematrix.font import write
from wirematrix.golly import bgolly_engine, find_bgolly, read_pattern
from wirematrix.grid import Grid, Point
from wirematrix.library import Delay, Xor
from wirematrix.placement import beside
from wirematrix.verify import ENGINES, Engine, VerifyError, check_entity, probe
from wirematrix.verilog_model import to_verilog_model


def xor_wires() -> Circuit:
    circuit = Circuit('XorWires')
    xor = circuit.add(Xor)
    circuit.add_input('A') >> xor.A
    circuit.add_input('B') >> xor.B
    xor.Y >> circuit.add_output('Y')
    return circuit


def error(make: Callable[[], Entity | Circuit], engine: Engine = Grid.run) -> str | None:
    try:
        check_entity(make, engine=engine)
    except VerifyError as e:
        return str(e)
    return None


def run_all(circuit: Circuit) -> dict[str, list[int]]:
    simulation = circuit.simulate()
    simulation.run(1000)
    return simulation.history


def xor3() -> Circuit:
    circuit = Circuit('Xor3')
    pins = [circuit.add_input(name, at=(0, y)) for name, y in (('A', 0), ('B', 14), ('C', 24))]
    first = circuit.add(Xor, at=(12, 5))
    second = circuit.add(Xor, at=(28, 10))
    pins[0] >> first.A
    pins[1] >> first.B
    first.Y >> second.A
    pins[2] >> second.B
    second.Y >> circuit.add_output('Y', at=(44, 12))
    return circuit


with subtest('Xor with wires'):
    circuit = xor_wires()
    shape = circuit.element.variants[0]
    is_deeply_ok((shape.delay, shape.period), ({'Y': 14 + 4 + 12}, Period(5)), 'calculated timing')
    is_deeply_ok(probe(shape).delay, shape.delay, 'measured delay')
    for a, b in product((False, True), repeat=2):
        circuit.input.update(A=a, B=b)
        circuit.logic()
        is_ok(circuit.output['Y'], a != b, f'logic of {a:d} and {b:d}')
    is_ok(error(xor_wires), None, 'the simulation does what the logic says')

with subtest('Xor with wires in bgolly'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    is_ok(error(xor_wires, bgolly_engine), None, 'works')

with subtest('Rendered pattern'), tempdir() as directory:
    circuit = xor_wires()
    circuit.input.update(A=False, B=True)
    grid = read_pattern(render_entity(circuit, directory.child('xor.rle')))
    heads = [p for p, state in grid.run(30).items() if state == HEAD]
    # Wires of 4 cells are added on each side of the circuit.
    is_deeply_ok(heads, [(34, 7)], 'the head is on Y after the delay')

with subtest('Two gates'):
    is_ok(error(xor3), None, 'works')
    circuit = xor3()
    circuit.input.update(A=True, B=True, C=True)
    circuit.logic()
    is_ok(circuit.output['Y'], True, 'logic')

with subtest('A circuit is an element of another one'):

    def nested() -> Circuit:
        circuit = Circuit('Nested')
        inner = circuit.add(xor_wires(), at=(10, 0), orientation='m180')
        for name in 'AB':
            circuit.add_input(name, at=(0, inner.ports[name].at[1])) >> inner.ports[name]
        inner.Y >> circuit.add_output('Y', at=(50, inner.Y.at[1]))
        return circuit

    is_ok(error(nested), None, 'works')
    inner = xor_wires()
    Circuit('Outer').add(inner, at=(0, 0))
    throws_ok(lambda: Circuit('Outer').add(inner, at=(0, 0)), CircuitError, 'placed twice')
    throws_ok(lambda: inner.add_input('C', at=(0, 7)), CircuitError, 'changed after that')

with subtest('A check makes a circuit once, and leaves it as it was'):
    made: list[Circuit] = []

    def make() -> Circuit:
        made.append(xor_wires())
        return made[-1]

    is_ok(error(make), None, 'works with all the periods')
    is_ok(len(made), 1, 'made once')
    is_ok(error(lambda: made[0]), None, 'works again')

with subtest('Wires are made longer until the signals meet'):

    def skewed(y: int = 14) -> Circuit:
        circuit = Circuit('Skewed')
        xor = circuit.add(Xor, at=(12, 5))
        circuit.add_input('A', at=(0, 0)) >> xor.A
        circuit.add_input('B', at=(14, y), facing='S') >> xor.B
        xor.Y >> circuit.add_output('Y', at=(30, 7))
        return circuit

    circuit = skewed()
    is_deeply_ok(circuit.element.variants[0].delay, {'Y': 30}, 'delay of the longest way')
    is_deeply_ok([link.delay for link in circuit.connections], [14, 14, 12], 'delays of wires')
    is_ok(error(skewed), None, 'works')
    throws_ok(lambda: skewed(11).element, TimingError, 'class of the error without room')
    throws_ok(lambda: skewed(11).element, re.compile('Xor: B comes 12 too early'), 'message')

with subtest('Pins without a place'):

    def loose(orientation: str = 'r0') -> Circuit:
        circuit = Circuit('Loose')
        xor = circuit.add(Xor, at=(0, 0), orientation=orientation)
        a, b = circuit.add_input('A'), circuit.add_input('B')
        a >> xor.A
        b >> xor.B
        xor.Y >> circuit.add_output('Y')
        return circuit

    circuit = loose()
    throws_ok(lambda: circuit.pins['A'].at, re.compile('A has no place until'), 'before it is compiled')
    is_ok(error(loose), None, 'works')
    shape = circuit.element.variants[0]
    is_deeply_ok({p.at[0] for p in shape.inputs.values()}, {0}, 'inputs on the left edge')
    is_ok(shape.outputs['Y'].at[0], shape.width - 1, 'output on the right edge')
    places = {name: pin.at for name, pin in circuit.pins.items()}
    ok(places['A'][1] < places['B'][1], 'in the order of the ports')
    flipped = loose(orientation='m180')
    ok(flipped.element and flipped.pins['A'].at[1] > flipped.pins['B'].at[1], 'also when flipped')

    def three() -> Circuit:
        circuit = Circuit('Three')
        first, second = circuit.add(Xor, at=(0, 0)), circuit.add(Xor, at=(20, 3))
        # Declared in an order that would make the wires cross.
        for name, port in (('C', second.B), ('B', first.B), ('A', first.A)):
            circuit.add_input(name) >> port
        first.Y >> second.A
        second.Y >> circuit.add_output('Y')
        return circuit

    is_ok(error(three), None, 'a pin goes around those of nearer elements')

    def mixed() -> Circuit:
        circuit = Circuit('Mixed')
        xor = circuit.add(Xor, at=(0, 0))
        circuit.add_input('A', at=(-20, 0)) >> xor.A
        circuit.add_input('B', facing='S') >> xor.B
        xor.Y >> circuit.add_output('Y')
        return circuit

    circuit = mixed()
    is_ok(error(mixed), None, 'works with a fixed pin and another side')
    ok(circuit.element and circuit.pins['A'].at == (-20, 0), 'the fixed pin stays')
    ok(circuit.pins['B'].at[1] > 9, 'the other one is below')

    circuit = Circuit('Impossible')
    pins = [circuit.add_input('A', at=(0, 0)), circuit.add_input('B', at=(0, 6))]
    outputs = [circuit.add_output('Y', at=(20, 6)), circuit.add_output('Z', at=(20, 0))]
    pins[0] >> outputs[0]
    pins[1] >> outputs[1]
    circuit.add_input('C') >> circuit.add_output('X')
    throws_ok(lambda: circuit.element, re.compile('no places found .* cross'), 'message')

with subtest('Elements without a place'):

    def parity(at: Point | None = None) -> Circuit:
        circuit = Circuit('Parity')
        left, right, last = circuit.add(Xor, at=at), circuit.add(Xor), circuit.add(Xor)
        for name, port in zip('ABCD', (left.A, left.B, right.A, right.B), strict=True):
            circuit.add_input(name) >> port
        left.Y >> last.A
        right.Y >> last.B
        last.Y >> circuit.add_output('Y')
        return circuit

    circuit = parity()
    throws_ok(lambda: circuit.parts[0].at, re.compile('Xor has no place until'), 'before it is compiled')
    throws_ok(lambda: circuit.parts[0].A.at, CircuitError, 'nor its ports')
    is_ok(error(parity), None, 'works')
    circuit.element
    left, right, last = (part.at for part in circuit.parts)
    ok(left[0] == right[0] < last[0], 'columns')
    ok(left[1] < last[1] < right[1], 'the last one between those that feed it')

    circuit = parity(at=(100, 50))
    is_ok(error(lambda: parity(at=(100, 50))), None, 'works around a fixed one')
    circuit.element
    is_deeply_ok(circuit.parts[0].at, (100, 50), 'the fixed one stays')

with subtest('Delay in a circuit'):

    def delayed() -> Circuit:
        circuit = Circuit('Delayed')
        delay = circuit.add(Delay(20), at=(5, 0))
        circuit.add_input('A', at=(0, delay.A.at[1])) >> delay.A
        delay.Y >> circuit.add_output('Y', at=(20, delay.Y.at[1]))
        return circuit

    is_ok(delayed().element.variants[0].delay['Y'], 20 + 5 + 20 - delayed().parts[0].Y.at[0], 'sum')
    is_ok(error(delayed), None, 'works')
    is_ok(delayed().simulate().run_until(), None, 'silent without a signal')

with subtest('One output to several inputs'):

    def split(*steps: int) -> Circuit:
        circuit = Circuit('Split')
        source, xor = circuit.add_input('A'), circuit.add(Xor)
        source >> xor.A
        circuit.add_input('B') >> xor.B
        (source >> circuit.add_output('Same')).put(*steps)
        for name in ('Y', 'Z'):
            xor.Y >> circuit.add_output(name)
        return circuit

    is_ok(error(split), None, 'works')
    circuit = split()
    circuit.input['A'] = True
    circuit.logic()
    is_deeply_ok(dict(circuit.output), {'Same': True, 'Y': True, 'Z': True}, 'logic')
    ok(all(circuit.simulate().run_until(**{name: True}) for name in circuit.output), 'simulation')

    circuit = split(1)
    is_deeply_ok({k: len(v) for k, v in run_all(circuit).items()}, {'Same': 1, 'Y': 1, 'Z': 1}, 'shared electron')
    is_ok(error(lambda: split(1)), None, 'electron on the shared part works')
    circuit = split(circuit.connections[2].delay)
    is_deeply_ok(run_all(circuit), {'Same': [0], 'Y': [], 'Z': []}, 'electron after it')

    def late(generations: int, swap: bool) -> Circuit:
        circuit = Circuit('Late')
        source, xor = circuit.add_input('A'), circuit.add(Xor)
        delay = circuit.add(Delay(generations))
        source >> delay.A
        delay.Y >> (xor.A if swap else xor.B)
        source >> (xor.B if swap else xor.A)
        xor.Y >> circuit.add_output('Y')
        return circuit

    for generations, swap in product((1, 9, 20), (False, True)):
        is_ok(error(lambda: late(generations, swap)), None, f'meets itself after {generations}, {swap}')

    def nested() -> Circuit:
        circuit = Circuit('Nested')
        inner = circuit.add(split(1))
        source = circuit.add_input('A')
        source >> inner.A
        circuit.add_input('B') >> inner.B
        for name in ('Same', 'Y', 'Z'):
            inner.ports[name] >> circuit.add_output(name)
        return circuit

    is_ok(error(nested), None, 'works in another circuit')

with subtest('Labels'):

    def labelled(fixed: bool = False) -> Circuit:
        circuit = xor_wires()
        circuit.add_label('XOR', circuit.parts[0])
        for name, pin in circuit.pins.items():
            circuit.add_label(name, pin)
        if fixed:
            circuit.add_label('IN THE WAY\nOF WIRES', (-60, 0))
        return circuit

    plain, shape = (make().element.variants[0] for make in (xor_wires, labelled))
    is_deeply_ok(shape.delay, plain.delay, 'wires stay as they were')
    is_ok(len(shape.cells) - len(plain.cells), sum(len(write(text)) for text in ('XOR', 'A', 'B', 'Y')), 'letters')
    is_ok(error(labelled), None, 'works')

    circuit = Circuit('Close')
    pin = circuit.add_input('A')
    pin >> circuit.add_output('Y')
    for _ in range(4):
        circuit.add_label('H', pin)
    # The cells of a letter are at most 2 apart, and the ones of two labels more than 3.
    shape = circuit.element.variants[0]
    left = {p for p in shape.cells if p[1] != shape.ports['A'].at[1]}
    sizes: list[int] = []
    while left:
        front = {left.pop()}
        size = 0
        while front:
            size += len(front)
            front = {p for p in left if any(max(abs(p[0] - q[0]), abs(p[1] - q[1])) <= 3 for q in front)}
            left -= front
        sizes.append(size)
    is_deeply_ok(sizes, [len(write('H'))] * 4, 'labels of one pin are apart')
    is_ok(error(lambda: labelled(fixed=True)), None, 'works with one that has its place')

    # Just above there is no room, and what is below is behind another wire.
    limits = (-40, -40, 40, 40)
    above = {(x, y) for x in range(-40, 10) for y in range(-40, 0)}
    below = {(x, 4) for x in range(-40, 41)}
    taken = above | below | {(x, y) for x in range(-40, 41) for y in (-1, 0, 1, 3, 5)}
    is_deeply_ok(beside(write('H'), (0, 0, 0, 0), limits, taken), (-1, 6), 'the nearest place')
    x, y = beside(write('H'), (0, 0, 0, 0), limits, taken, below) or (0, 0)
    ok(x >= 10 and y < 0, 'a farther one that is not behind another wire')
    everywhere = taken | {(x, y) for x in range(-40, 41) for y in range(-40, 0)}
    is_deeply_ok(beside(write('H'), (0, 0, 0, 0), limits, everywhere, below), (-1, 6), 'or behind it after all')

    def outer() -> Circuit:
        circuit = Circuit('Outer')
        inner = circuit.add(labelled(), orientation='m180')
        for name in 'AB':
            circuit.add_input(name) >> inner.ports[name]
        inner.Y >> circuit.add_output('Y')
        circuit.add_label('INNER', inner)
        return circuit

    is_ok(error(outer), None, 'works in another circuit')
    circuit = xor_wires()
    throws_ok(lambda: circuit.add_label('\u017b', circuit.parts[0]), re.compile('no letters'), 'unknown letter')
    throws_ok(lambda: circuit.add_label(' ', (0, 0)), ValueError, 'nothing to write')
    throws_ok(lambda: circuit.add_label('A', xor_wires().pins['A']), CircuitError, 'pin of another circuit')
    throws_ok(lambda: circuit.add_label('A', xor_wires().parts[0]), CircuitError, 'element of another circuit')
    throws_ok(
        lambda: circuit.add_label('A', (0, 0), of=xor_wires().parts[0]),
        CircuitError,
        'about an element of another circuit',
    )

    circuit = Circuit('Tight')
    pin = circuit.add_input('A', at=(0, 0))
    pin >> circuit.add_output('Y', at=(9, 0))
    for name, y, facing in (('B', -2, 'N'), ('C', 2, 'S')):
        circuit.add_input(name, at=(5, y), facing=facing)
    circuit.add_label('A', pin)
    throws_ok(lambda: circuit.element, CircuitError, 'pins on all the sides')

with subtest('An input without a wire'):
    for period in (None, 4, 6):
        circuit = Circuit('Same', period=period)
        xor = circuit.add(Xor)
        circuit.ground(xor.B)
        circuit.add_input('A') >> xor.A
        xor.Y >> circuit.add_output('Y')
        for name, engine in ENGINES.items():
            if name != 'bgolly' or find_bgolly():
                check_entity(lambda circuit=circuit: circuit, engine=engine)
                pass_ok(f'period {period}: a 0 in {name}')
        throws_ok(lambda: xor.B, AttributeError, 'it is no port any more')
        seen: list[bool] = []
        for value in (False, True):
            circuit.input['A'] = value
            circuit.logic()
            seen.append(circuit.output['Y'])
        is_deeply_ok(seen, [False, True], 'the other input alone')

    # The same with a nested circuit around the gate.
    for period in (None, 4, 6):
        inner = Circuit('Inner', period=period)
        xor = inner.add(Xor)
        inner.add_input('A') >> xor.A
        inner.add_input('B') >> xor.B
        xor.Y >> inner.add_output('Y')
        circuit = Circuit('Outer', period=period)
        part = circuit.add(inner)
        circuit.add_input('A') >> part.A
        circuit.ground(part.B)
        part.Y >> circuit.add_output('Y')
        for name, engine in ENGINES.items():
            if name != 'bgolly' or find_bgolly():
                check_entity(lambda circuit=circuit: circuit, engine=engine)
                pass_ok(f'period {period}: a nested circuit in {name}')
        circuit.input['A'] = True
        circuit.logic()
        ok(circuit.output['Y'], 'its other input alone')
        like_ok(to_verilog_model(circuit), r'module Outer', 'in Verilog')

with subtest('Ports that touch'):

    def neighbours(right: int, down: int) -> Circuit:
        """Two elements with wires of their own, the second one so far from the first one."""
        circuit = Circuit('Touching')
        first, second = circuit.add(Delay(6), at=(10, 0)), circuit.add(Delay(6), at=(10 + right, down))
        circuit.add_input('A', at=(-10, -10)) >> first.A
        circuit.add_input('B', at=(-10, 20)) >> second.A
        first.Y >> circuit.add_output('Y', at=(50, -10))
        second.Y >> circuit.add_output('Z', at=(50, 20))
        return circuit

    # There are wires for all of this, but a signal from the first one would come out of the second one as well.
    for right, ends in ((6, ('Delay.Y', 'Delay-2.A')), (-6, ('Delay.A', 'Delay-2.Y'))):
        throws_ok(
            lambda right=right: neighbours(right, 1).element,
            re.compile(f'{ends[0]} and {ends[1]} touch at .* but nothing connects them'),
            f'without a connection, {right}',
        )
    check_entity(lambda: neighbours(12, 1))
    pass_ok('far enough from each other')

    for right, where in ((5, 'in the same cell'), (6, 'side by side')):
        circuit = Circuit('Joined')
        first, second = circuit.add(Delay(6), at=(10, 0)), circuit.add(Delay(6), at=(10 + right, 0))
        circuit.add_input('A') >> first.A
        first.Y >> second.A
        second.Y >> circuit.add_output('Y')
        check_entity(lambda circuit=circuit: circuit)
        pass_ok(f'with a connection, {where}')

with subtest('Mistakes'):
    circuit = Circuit('Wrong')
    pin = circuit.add_input('A', at=(0, 0))
    other = circuit.add_input('B', at=(0, 14))
    xor = circuit.add(Xor, at=(12, 5))
    throws_ok(lambda: circuit.element, re.compile('not connected: Xor.A, Xor.B'), 'loose inputs')
    throws_ok(lambda: xor.A >> pin, re.compile('from an output to an input'), 'direction')
    throws_ok(lambda: xor.C, AttributeError, 'unknown port')
    throws_ok(lambda: circuit.add_input('A', at=(0, 5)), CircuitError, 'the same pin')
    pin >> xor.A
    throws_ok(lambda: other >> xor.A, re.compile('Xor.A is connected already'), 'two wires to one input')
    throws_ok(lambda: Circuit('Other').add(Xor, at=(0, 0)).Y >> xor.B, CircuitError, 'other circuit')
    xor.Y >> xor.B
    throws_ok(lambda: circuit.element, re.compile('loop without a memory.*Xor'), 'loop')

    throws_ok(
        lambda: circuit.ground(xor.A), re.compile('Xor.A is connected already'), 'a wire to an input on the ground'
    )
    throws_ok(
        lambda: circuit.ground(xor.Y), re.compile('Xor.Y is not an input of an element'), 'an output on the ground'
    )
    throws_ok(lambda: circuit.ground(pin), CircuitError, 'a pin on the ground')

    circuit = xor_wires()
    circuit.add_input('C', at=(5, 7))
    throws_ok(lambda: circuit.element, re.compile('C .* on the edge'), 'pin inside')
    throws_ok(
        lambda: circuit.add_input('Twin', at=circuit.pins['C'].at),
        re.compile('pins C and Twin are both at'),
        'two pins',
    )

    circuit = Circuit('Crossed')
    a = circuit.add_input('A', at=(0, 0))
    b = circuit.add_input('B', at=(0, 5))
    a >> circuit.add_output('Y', at=(20, 5))
    b >> circuit.add_output('Z', at=(20, 0))
    throws_ok(lambda: circuit.element, RouteError, 'wires that would cross')

done_testing()
