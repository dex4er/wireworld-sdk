import random

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'add', 'circuit.py')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE)


def wanted(orders: list[tuple[str, int | None]], rounds: int = 1) -> list[tuple[int, int]]:
    """A and B after each order, as the programmer thinks of it."""
    a = b = 0
    states: list[tuple[int, int]] = []
    for what, number in orders * rounds:
        if number is not None:
            a = number
        else:
            b = (a + (b if what == 'ADD' else 0)) % (1 << module.BITS)
        states.append((a, b))
    return states


with subtest('The cells'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['Add'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the same as the model in {name}')
    # B gets a number that does not depend on the one before, so each round is the same.
    grid = module.circuit.element.variants[0].cells.run(2 * module.ROUND)
    ok(grid.run(module.ROUND) == grid, 'a round ends as it has begun')

with subtest('The clock'):
    ok(0 < module.circuit.loop <= module.TICK * module.STEP, 'the sum is back before the next order')
    is_ok(module.TICK % module.ORDERS, 1, 'each tick finds the next order on the tapes')

with subtest('The numbers'):
    is_deeply_ok(module.results(module.circuit), [0, 5, 5, 8, 11, 11, 1, 7], 'the default')
    chance = random.Random(1)
    for _ in range(6):
        orders: list[tuple[str, int | None]] = [
            ('MOV', chance.randrange(1 << module.BITS))
            if chance.random() < 0.4
            else (chance.choice(('MOV', 'ADD', 'ADD')), None)
            for _ in range(module.ORDERS)
        ]
        numbers = [b for _, b in wanted(orders)]
        is_deeply_ok(module.results(module.processor('Add', orders)), numbers, ' '.join(map(str, numbers)))

with subtest('The lamps'):
    # The moment when B has done an order and A has not done the next one yet.
    orders = module.program(module.PROGRAM)
    simulation = module.circuit.simulate()
    simulation.run(720)
    for number, state in enumerate(wanted(orders, 2), 1):
        shown = simulation.shows
        found = tuple(sum(bool(shown[f'{name}{bit}']) << bit for bit in range(module.BITS)) for name in 'AB')
        is_deeply_ok(found, state, f'after the order {number}')
        simulation.run(module.TICK * module.STEP)

done_testing()
