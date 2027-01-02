import random
import re
from collections.abc import Callable

from Pyjo.Test import *

from wirematrix import Circuit, CircuitError, Entity, TimingError
from wirematrix.golly import find_bgolly
from wirematrix.library import Clock, FlipFlopD, FlipFlopRS, FlipFlopT, Nor, Not, Or, Xor
from wirematrix.verify import ENGINES, VerifyError, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def toggle(period: int) -> Circuit:
    """It changes with each signal on C."""
    circuit = Circuit('Toggle', period=period)
    inverter, flip_flop = circuit.add(Not), circuit.add(FlipFlopD)
    circuit.add_input('C') >> flip_flop.C
    inverter.Y >> flip_flop.D
    flip_flop.Q >> inverter.A
    flip_flop.Q >> circuit.add_output('Q')
    return circuit


def parity(period: int) -> Circuit:
    """Whether the number of signals on X was odd, with a gate that gets one signal of the loop and one from outside."""
    circuit = Circuit('Parity', period=period)
    gate, flip_flop = circuit.add(Xor), circuit.add(FlipFlopD)
    x, clock = circuit.add_input('X'), circuit.add_input('C')
    x >> gate.B
    gate.Y >> flip_flop.D
    clock >> flip_flop.C
    flip_flop.Q >> gate.A
    flip_flop.Q >> circuit.add_output('Q')
    return circuit


def ring(period: int) -> Circuit:
    """A counter of Johnson: three flip-flops in a loop of which one connection is inverted."""
    circuit = Circuit('Ring', period=period)
    inverter, clock = circuit.add(Not), circuit.add_input('C')
    bit = inverter.Y
    for _ in range(3):
        flip_flop = circuit.add(FlipFlopD)
        bit >> flip_flop.D
        clock >> flip_flop.C
        bit = flip_flop.Q
    bit >> inverter.A
    bit >> circuit.add_output('Q')
    return circuit


def noise(period: int) -> Circuit:
    """Numbers that look random, from a shift register with two loops. S starts it."""
    circuit = Circuit('Noise', period=period)
    start, clock = circuit.add_input('S'), circuit.add_input('C')
    first = circuit.add(Or, at=(-20, -3))
    mixed = circuit.add(Xor, at=(60, -40), orientation='m0')
    start >> first.B
    mixed.Y >> first.A
    bits = [first.Y]
    for number in range(3):
        flip_flop = circuit.add(FlipFlopD, at=(40 * number, 0))
        bits[-1] >> flip_flop.D
        clock >> flip_flop.C
        bits.append(flip_flop.Q)
    bits[-1] >> mixed.A
    bits[-2] >> mixed.B
    bits[-1] >> circuit.add_output('Q')
    return circuit


def states(circuit: Circuit, ticks: list[set[str]], apart: int) -> list[int]:
    """Q with each of the ticks, in the simulation."""
    simulation = circuit.simulate()
    period = circuit.period or 1
    # What was on the way at the start is over by then.
    start = -(-10 * circuit.loop // period) * period
    for number, names in enumerate(ticks):
        simulation.send(*names, at=start + number * apart)
    first = start + circuit.element.variants[0].delay['Q']
    simulation.run(first + len(ticks) * apart)
    times = set(simulation.history['Q'])
    return [int(first + number * apart in times) for number in range(len(ticks))]


def slots(circuit: Circuit, ticks: list[set[str]]) -> list[int]:
    """The same without time."""
    found: list[int] = []
    for names in ticks:
        circuit.input.update({name: name in names for name in circuit.input})
        circuit.logic()
        found.append(int(circuit.output['Q']))
    return found


rng = random.Random(6)
ALWAYS: list[set[str]] = [{'C'}] * 14
CASES: list[tuple[Callable[[int], Circuit], list[set[str]], str]] = [
    (toggle, ALWAYS, '01010101010101'),
    (ring, ALWAYS, '00011100011100'),
    (parity, [{'C', 'X'} if on == '1' else {'C'} for on in '10110100110010'], '01101100010001'),
    (noise, [{'C', 'S'}, *ALWAYS[1:]], '00010111001011'),
]

for make, ticks, expected in CASES:
    with subtest(make.__name__):
        for period in (4, 6):
            circuit = make(period)
            is_ok(circuit.loop % period, 0, f'the loop takes {circuit.loop} generations, whole periods of {period}')
            is_ok(''.join(map(str, states(circuit, ticks, circuit.loop))), expected, 'as fast as it can')
            is_ok(''.join(map(str, states(circuit, ticks, circuit.loop + 5 * period))), expected, 'slower')
            isnt_ok(''.join(map(str, states(circuit, ticks, circuit.loop - period))), expected, 'too fast')
            is_ok(''.join(map(str, slots(make(period), ticks))), expected, 'logic() without time')
            for name, engine in engines.items():
                check_entity(lambda: circuit, engine=engine)
                pass_ok(f'the cells and the simulation agree in {name}')

with subtest('A clock of its own'):

    def blink(period: int, first: int = 0) -> Circuit:
        circuit = Circuit('Blink')
        clock, inverter, flip_flop = circuit.add(Clock(period, first)), circuit.add(Not), circuit.add(FlipFlopD)
        clock.Y >> flip_flop.C
        inverter.Y >> flip_flop.D
        flip_flop.Q >> inverter.A
        flip_flop.Q >> circuit.add_output('Q')
        return circuit

    for first in (0, 48):
        circuit = blink(192, first)
        delay = circuit.element.variants[0].delay['Q']
        simulation = circuit.simulate()
        simulation.run(delay + 12 * 192)
        times = set(simulation.history['Q'])
        on = [int(delay + tick * 192 in times) for tick in range(12)]
        is_deeply_ok(on, [0, 1] * 6, f'every other time, with the first signal in {first}')
        for name, engine in engines.items():
            check_entity(lambda: circuit, engine=engine)
            pass_ok(f'the cells and the simulation agree in {name}')
    throws_ok(lambda: blink(60).element, re.compile('each 60 generations.* loop takes'), 'too fast')
    throws_ok(lambda: blink(60).element, TimingError, 'as a mistake in timing')

with subtest('Loops inside'):
    circuit = Circuit('Outer', period=6)
    inner, inverter = circuit.add(toggle(6)), circuit.add(Not)
    circuit.add_input('C') >> inner.C
    inner.Q >> inverter.A
    inverter.Y >> circuit.add_output('Y')
    is_ok(circuit.loop, toggle(6).loop, 'the loop of a part')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'a circuit with it in {name}')

    circuit = Circuit('Kept')
    flip_flop = circuit.add(FlipFlopD)
    circuit.add_input('C') >> flip_flop.C
    flip_flop.Q >> flip_flop.D
    flip_flop.Q >> circuit.add_output('Q')
    ok(circuit.loop > 0, 'a flip-flop that feeds itself')
    circuit = Circuit('Straight')
    circuit.add_input('A') >> circuit.add_output('Y')
    is_ok(circuit.loop, 0, 'none')

with subtest('Loops without a memory'):
    circuit = Circuit('Latch')
    upper, lower = circuit.add(Nor), circuit.add(Nor)
    circuit.add_input('R') >> upper.A
    circuit.add_input('S') >> lower.B
    upper.Y >> lower.A
    lower.Y >> upper.B
    upper.Y >> circuit.add_output('Q')
    throws_ok(lambda: circuit.element, re.compile('loop without a memory.*Nor, Nor-2'), 'gates alone')

    # Its output changes in the period of the signal, so it cannot start a loop.
    circuit = Circuit('Once')
    flip_flop, inverter = circuit.add(FlipFlopRS), circuit.add(Not)
    circuit.add_input('S') >> flip_flop.S
    flip_flop.Q >> inverter.A
    inverter.Y >> flip_flop.R
    flip_flop.Q >> circuit.add_output('Q')
    throws_ok(lambda: circuit.element, CircuitError, 'FlipFlopRS')

with subtest('Elements that say it'):
    is_deeply_ok([Entity(kind).registered for kind in (FlipFlopD, FlipFlopT, FlipFlopRS, Not)], [1, 1, 0, 0], 'library')

    class Wrong(Not):
        registered = True

    throws_ok(lambda: check_entity(lambda: Entity(Wrong)), VerifyError, 'check finds that it is not true')

done_testing()
