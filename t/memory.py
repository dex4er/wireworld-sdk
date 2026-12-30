import re

from Pyjo.Test import *

from wireworld import Circuit, Entity, Period
from wireworld.golly import find_bgolly
from wireworld.library import FlipFlopT, Memory, Xor
from wireworld.library.basic.memory import fold
from wireworld.verify import ENGINES, check_entity
from wireworld.wire import touches_itself

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('Loop'):
    for rows in (2, 4, 6, 10):
        for row_length in (rows + 2, rows + 3, 3 * rows):
            cells = fold(rows * row_length, rows)
            is_ok(len(cells), rows * row_length, f'{rows} rows of {row_length}')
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
        like_ok(error, re.compile(f'from 1 to {tap - 1} generations'), 'and the message says so')

with subtest('In all the engines'):
    for name, engine in engines.items():
        for number, bits, period, tap in ((11, 5, 108, 99), (0b11010010, 8, 6, 20), (5, 4, 4, 7)):
            check_entity(lambda: Entity(Memory(number, bits, period, tap)), engine=engine)
        pass_ok(name)

with subtest('Wrong ones'):
    throws_ok(lambda: Memory(1, 8, 2), re.compile('at least 3'), 'too fast')
    throws_ok(lambda: Memory(8, 3, 6), re.compile('8 does not fit into 3 bits'), 'too large')
    throws_ok(lambda: Memory(-1, 3, 6), re.compile('does not fit'), 'negative')
    throws_ok(lambda: Memory(1, 1, 6), re.compile('at least 8, not 6'), 'too short')
    throws_ok(lambda: Memory(1, 3, 5), re.compile('even number of cells'), 'an odd loop')
    throws_ok(lambda: Memory(1, 5, 6, tap=0), re.compile('a tap can be from 1'), 'a tap on Q itself')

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

done_testing()
