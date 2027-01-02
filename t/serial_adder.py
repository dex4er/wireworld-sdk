import random

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, Engine, bench, check_entity, verify_circuit

EXAMPLE = curfile().dirname().sibling('example', 'sequential', 'serial-adder', 'circuit.py')
TICK = 108
PERIOD = 6
BITS = 5
# The columns of 11 + 14, from the lowest one.
ROWS = {'A': '11010', 'CARRY': '00111', 'B': '01110', 'S': '10011'}

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def total(circuit: Circuit, numbers: tuple[int, int], bits: int, tick: int, engine: Engine) -> int:
    """The sum of two numbers that comes out of the cells, with a bit each tick."""
    shape = circuit.element.variants[0]
    slots = [
        {'C': True} | {name: bool(n >> bit & 1) for name, n in zip('AB', numbers, strict=True)} for bit in range(bits)
    ]
    delay = shape.delay['S']
    fired = bench(shape, slots, tick, (bits - 1) * tick + delay, engine).fired['S']
    return sum(1 << bit for bit in range(bits) if bit * tick + delay in fired)


with subtest('the adder'):
    adder: Circuit = load_module(EXAMPLE).serial_adder('Adder')
    is_ok(adder.loop, TICK, 'the carry needs a whole tick')
    rng = random.Random(1)
    bits = 24
    numbers = rng.getrandbits(bits - 1), rng.getrandbits(bits - 1)
    for name, engine in engines.items():
        is_ok(total(adder, numbers, bits, TICK, engine), sum(numbers), f'long numbers in {name}')
        is_ok(total(adder, (2 ** (bits - 1) - 1, 1), bits, TICK, engine), 2 ** (bits - 1), f'a long carry in {name}')
        isnt_ok(total(adder, numbers, bits, TICK - PERIOD, engine), sum(numbers), f'too fast in {name}')
        verify_circuit(adder, TICK, engine)
        pass_ok(f'and the simulation agrees in {name}')

with subtest('example/sequential/serial-adder/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['SerialAdder'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the sum in {name}')

    left = shape.outputs['S'].at[0] - circuit.pins['S'].at[0]
    top = shape.outputs['S'].at[1] - circuit.pins['S'].at[1]
    wires = [part.A.at for part in circuit.parts if part.name.startswith('Lamp')]
    places = [(left + x, top + y) for x, y in sorted(wires)]
    is_ok(len(places), len(ROWS), 'lamps')
    # In the order of the lamps from the left.
    seen = {name: list[int]() for name in ROWS}
    grid = shape.cells.run(BITS * TICK)
    is_ok(grid.run(BITS * TICK), grid, 'each round is the same')
    for time in range(BITS * TICK):
        for name, place in zip(('A', 'B', 'CARRY', 'S'), places, strict=True):
            if grid.get(place) == HEAD:
                seen[name].append(time)
        grid = grid.run(1)
    starts = [time % TICK for times in seen.values() for time in times]
    ok(max(starts) - min(starts) <= 4, 'the lamps are lit together')
    lit = {
        name: ''.join('01'[slot in {time // TICK for time in times}] for slot in range(BITS))
        for name, times in seen.items()
    }
    turn = lit['A'] + lit['A']
    first = next((shift for shift in range(BITS) if turn[shift : shift + BITS] == ROWS['A']), 0)
    is_deeply_ok({name: row[first:] + row[:first] for name, row in lit.items()}, ROWS, 'and show the addition')

done_testing()
