import random
import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity, Period
from wirematrix.golly import find_bgolly
from wirematrix.library import Clock, FlipFlopT, Memory, Xor
from wirematrix.library.basic.memory import readable, writable
from wirematrix.verify import ENGINES, Inputs, bench, check_entity
from wirematrix.wire import touches_itself

# For what takes long.
fastest = ENGINES['bgolly' if find_bgolly() else 'wireworld']
engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

# Bits and periods, small loops and large ones, with one bit in a pair of rows and with many.
SIZES = [(2, 4), (4, 4), (8, 4), (3, 5), (12, 5), (2, 6), (5, 6), (8, 6), (32, 6), (7, 7), (4, 13), (3, 40), (5, 108)]

with subtest('Loop'):
    for bits, period in SIZES:
        for make in (readable, writable):
            if make is readable and bits * period % 2:
                continue
            cells = make(bits, period).way
            is_ok(len(cells), bits * period, f'{make.__name__}: {bits} bits every {period} generations')
            # Without one of its cells, a loop is a wire.
            loops = [cells[i + 1 :] + cells[:i] for i in range(len(cells))]
            ok(not any(map(touches_itself, loops)), 'does not touch itself')

with subtest('Numbers'):
    for period in (3, 4, 5, 6, 7, 12, 40):
        for bits in range(1, 9):
            if bits * period < 8 or bits * period % 2:
                continue
            for number in {0, 1, 2**bits - 1, 0b10110010 % 2**bits}:
                check_entity(lambda: Entity(Memory(number, bits, period)))
        pass_ok(f'a bit every {period} generations')
    shape = Memory(11, 5, 6).element.variants[0]
    is_deeply_ok((shape.period, shape.delay), (Period(6, 6), {'Q': 0}), 'period and delay')
    memory = Memory(11, 5, 6)
    seen: list[bool] = []
    for _ in range(10):
        memory.logic()
        seen.append(bool(memory.Q))
    is_ok(''.join('01'[bit] for bit in seen), '1101011010', 'from the lowest bit, and again')

with subtest('Taps'):
    # All the places where one can be, on each of the sides.
    for bits, period in ((4, 4), (5, 6), (8, 6), (3, 40)):
        error = ''
        tap = 0
        while not error:
            tap += 1
            try:
                Memory(1, bits, period, tap)
            except ValueError as e:
                error = str(e)
                continue
            check_entity(lambda: Entity(Memory(0b10110101 % 2**bits, bits, period, tap)))
        ok(tap > bits * period // 4, f'{tap - 1} taps of {bits} bits every {period} generations')
        like_ok(error, re.compile(f'can be 1 to {tap - 1} '), 'and the message says so')
        # The other turns at the right.
        inner = [other for other in readable(bits, period).taps if other > tap]
        for other in inner:
            check_entity(lambda: Entity(Memory(0b10110101 % 2**bits, bits, period, other)))
        pass_ok(f'and {len(inner)} at the turns')

with subtest('Write'):
    for bits, period in SIZES:
        # The large ones take long, and they differ only in the number of rows.
        for number in {0, 2**bits - 1, 0b10110010 % 2**bits} if bits * period < 50 else {0b10110010 % 2**bits}:
            check_entity(lambda: Entity(Memory(number, bits, period, write=True)), engine=fastest)
        pass_ok(f'{bits} bits every {period} generations')

    # Longer rows of signals, so that each bit is written many times, with each of the taps at the ends.
    rng = random.Random(1)
    for bits, period in ((2, 4), (4, 4), (8, 4), (3, 5), (8, 6), (5, 20)):
        taps = writable(bits, period).taps
        for tap in (None, *{min(taps), max(taps)}) if taps else (None,):
            number = rng.getrandbits(bits)
            shape = Memory(number, bits, period, tap, write=True).element.variants[0]
            slots: list[Inputs] = [{'W': rng.random() < 0.6, 'D': rng.random() < 0.5} for _ in range(12 * bits)]
            kept = [bool(number >> bit & 1) for bit in range(bits)]
            before: list[bool] = []
            after: list[bool] = []
            for slot, given in enumerate(slots):
                before.append(kept[slot % bits])
                if given['W']:
                    kept[slot % bits] = given['D']
                after.append(kept[slot % bits])
            first = shape.delay['Q']
            time = (len(slots) - 1) * period + first
            for name, engine in engines.items():
                fired = bench(shape, slots, period, time, engine).fired
                expected = [slot * period + first for slot, on in enumerate(before) if on]
                is_deeply_ok(fired['Q'], expected, f'{bits} bits every {period}, a tap at {tap}, in {name}')
                if tap is not None:
                    times = [slot * period + first + tap for slot, on in enumerate(after) if on]
                    seen_there = [t for t in fired['Tap'] if t >= first + tap]
                    is_deeply_ok(seen_there, [t for t in times if t <= time], 'the tap shows what is written')

    for bits, period in ((8, 4), (8, 6), (3, 40)):
        taps = writable(bits, period).taps
        # All of them in a small loop, and some of each side in a large one.
        turns = [tap for tap, side in taps.items() if side == 'E']
        for tap in {*[*taps][:: len(taps) // 15 + 1], *turns}:
            check_entity(lambda: Entity(Memory(0b10110101 % 2**bits, bits, period, tap, write=True)), engine=fastest)
        pass_ok(f'{len(taps)} taps of {bits} bits every {period} generations')

with subtest('In all the engines'):
    for name, engine in engines.items():
        for number, bits, period, tap in ((11, 5, 108, 99), (0b11010010, 8, 6, 20), (5, 4, 4, 7)):
            check_entity(lambda: Entity(Memory(number, bits, period, tap)), engine=engine)
            if period < 50:
                check_entity(lambda: Entity(Memory(number, bits, period, write=True)), engine=engine)
        pass_ok(name)

with subtest('Wrong ones'):
    throws_ok(lambda: Memory(1, 8, 2), re.compile('at least 3'), 'too fast')
    throws_ok(lambda: Memory(8, 3, 6), re.compile('8 does not fit into 3 bits'), 'too large')
    throws_ok(lambda: Memory(-1, 3, 6), re.compile('does not fit'), 'negative')
    throws_ok(lambda: Memory(1, 1, 6), re.compile('at least 8, not 6'), 'too short')
    throws_ok(lambda: Memory(1, 3, 5), re.compile('even number of cells'), 'an odd loop')
    throws_ok(lambda: Memory(1, 5, 3, write=True), re.compile('at least 4 generations'), 'too fast to be written')
    throws_ok(lambda: Memory(1, 2, 4, tap=3, write=True), re.compile('no place for a tap'), 'a tap where the gates are')
    throws_ok(lambda: Memory(1, 8, 6, tap=30, write=True), re.compile('15 to 27 or 29 or 46 generations'), 'a gap')
    throws_ok(lambda: Memory(1, 5, 6, tap=0), re.compile('a tap can be 1 to'), 'a tap on Q itself')

with subtest('With other elements'):
    for period in (4, 6):
        # The bits in which both numbers differ, and whether there was an odd number of them so far.
        circuit = Circuit('Compare')
        a, b = circuit.add(Memory(0b11010010, 8, period)), circuit.add(Memory(0b10011010, 8, period))
        xor, parity = circuit.add(Xor), circuit.add(FlipFlopT)
        a.Q >> xor.A
        b.Q >> xor.B
        xor.Y >> parity.T
        xor.Y >> circuit.add_output('Y')
        parity.Q >> circuit.add_output('Odd')
        is_deeply_ok(circuit.element.variants[0].period, Period(period, period), f'period {period}')
        for name, engine in engines.items():
            check_entity(lambda: circuit, engine=engine)
            pass_ok(f'works in {name}')

with subtest('Copy and clear'):
    for period in (4, 6):
        number = 0b11010010
        circuit = Circuit('Copy')
        source, target = circuit.add(Memory(number, 8, period)), circuit.add(Memory(0b111, 8, period, write=True))
        source.Q >> target.D
        circuit.add_input('W') >> target.W
        target.Q >> circuit.add_output('Q')
        for name, engine in engines.items():
            check_entity(lambda: circuit, engine=engine)
            pass_ok(f'a bit every {period} generations in {name}')

        delay = circuit.element.variants[0].delay['Q']
        simulation = circuit.simulate()
        for slot in range(8, 16):
            simulation.send('W', at=slot * period)
        simulation.run(40 * period + delay)
        shown = [slot * period + delay in simulation.history['Q'] for slot in range(40)]
        is_ok(sum(shown[24:32]), number.bit_count(), 'one round of W copies all the bits')
        is_deeply_ok(shown[24:32], shown[32:40], 'and they stay')

    memory = Memory(0b1011, 4, 6, write=True)
    for _ in range(4):
        memory.D, memory.W = False, True
        memory.logic()
    is_ok(memory.number, 0, 'one round of W alone clears them')

with subtest('Loop through gates'):
    for period in (4, 6):
        # Each bit changes when there is a signal on A.
        circuit = Circuit('Change')
        memory = circuit.add(Memory(0b10011010, 8, period, write=True), at=(0, 0))
        xor = circuit.add(Xor, at=(20, -20), orientation='m0')
        circuit.add_input('A', at=(60, -30), facing='E') >> xor.A
        circuit.add(Clock(period), at=(-30, 10)).Y >> memory.W
        xor.Y >> memory.D
        memory.Q >> xor.B
        memory.Q >> circuit.add_output('Q', at=(60, 30))
        is_ok(circuit.loop, 0, 'the memory goes on, so it does not wait for the loop')
        for name, engine in engines.items():
            check_entity(lambda: circuit, engine=engine)
            pass_ok(f'a bit every {period} generations in {name}')

done_testing()
