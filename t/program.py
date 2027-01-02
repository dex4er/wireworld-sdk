import random

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import Circuit
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'program', 'circuit.py')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE)

# The address, the word, A and B.
type State = tuple[int, int, int, int]


def wanted(words: list[int], orders: int) -> list[State]:
    """What is there after each order, as the programmer thinks of it."""
    address = a = b = 0
    states: list[State] = []
    for _ in range(orders):
        word = words[address]
        if word & module.WRITE_A:
            a = word % module.WRITE_A
        if word & module.WRITE_B:
            b = a
        states.append((address, word, a, b))
        address = 0 if word & module.JUMP else (address + 1) % module.ORDERS
    return states


def seen(circuit: Circuit, orders: int) -> list[State]:
    """What the lamps show in each period."""
    simulation = circuit.simulate()
    rows = [
        [f'P{bit}' for bit in range(module.ADDRESS)],
        list(module.NAMES),
        [f'A{bit}' for bit in range(module.BITS)],
        [f'B{bit}' for bit in range(module.BITS)],
    ]
    states: list[State] = []
    for _ in range((orders + 2) * module.TICK // module.STEP):
        shown = simulation.shows
        address, word, a, b = (sum(bool(shown[name]) << bit for bit, name in enumerate(row)) for row in rows)
        states.append((address, word, a, b))
        simulation.run(module.STEP)
    return states


def faults(circuit: Circuit, words: list[int], orders: int) -> list[str]:
    """The orders that never show, and the lamps that change more often than the program tells them to."""
    states, right = seen(circuit, orders), wanted(words, orders)
    tick = module.TICK // module.STEP
    first: list[int] = []
    for order, state in enumerate(right):
        # An order comes to the lamps of B a whole tick after the one of the clock.
        places = [place for place in range(order * tick, (order + 3) * tick) if states[place : place + 1] == [state]]
        if not places:
            return [f'the order {order} is never there']
        first.append(places[0])
    return [
        f'{name} {bit}'
        for row, (name, bits) in enumerate((('P', module.ADDRESS), ('word', len(module.NAMES)), ('A', 4), ('B', 4)))
        for bit in range(bits)
        if sum((states[i][row] ^ states[i + 1][row]) >> bit & 1 for i in range(first[0], first[-1]))
        != sum((one[row] ^ two[row]) >> bit & 1 for one, two in zip(right, right[1:], strict=False))
    ]


with subtest('The cells'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['Program'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the same as the model in {name}')
    # The counter can keep a 0 in two ways, so the cells are the same again after the program has run twice.
    run = engines.get('bgolly', engines['wireworld'])
    grid = run(module.circuit.element.variants[0].cells, 2 * module.TICK)
    rounds = len(module.PROGRAM.split(';')) * module.TICK
    ok(run(grid, 2 * rounds) == grid, 'two rounds of the program end as they have begun')
    ok(run(grid, rounds) != grid, 'and one does not')

with subtest('The orders'):
    words = module.program(module.PROGRAM)
    is_deeply_ok(words, [0b0010101, 0b0100000, 0b0011100, 0b0010011, 0b0100000, 0b1000000, 0, 0], 'the words')
    for word in words:
        is_ok(module.encode(module.decode(word)), word, module.decode(word))
    is_deeply_ok(faults(module.circuit, words, 14), [], 'every lamp changes only when it should')

with subtest('Other programs'):
    chance = random.Random(1)
    for _ in range(4):
        text = '; '.join(
            chance.choice([f'MOV A,{chance.randrange(16)}', f'MOV A,{chance.randrange(16)}', 'MOV B,A', 'NOP'])
            for _ in range(chance.randrange(2, 8))
        )
        for lines in (text, f'{text}; JMP 0'):
            words = module.program(lines)
            circuit = module.processor('Program', words)
            is_deeply_ok(faults(circuit, words, 11), [], lines)
            is_deeply_ok(module.results(circuit), [state[3] for state in wanted(words, 8)], 'and B comes out')

done_testing()
