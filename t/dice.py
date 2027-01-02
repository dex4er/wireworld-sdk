from itertools import count, groupby
from typing import Any
from unittest import mock

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Grid
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.stream import STREAM_ENGINES
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'device', 'dice', 'circuit.py')
TICK = 360
# When the die rolls, and the faces in the order of rolling.
ROLLS = '000011101100101'
FACES = [2, 6, 4, 5, 3, 1]
# The dots of each face, in rows of the lamps.
PIPS = {1: '../.#./..', 2: '#./.../.#', 3: '#./.#./.#', 4: '##/.../##', 5: '##/.#./##', 6: '##/#.#/##'}

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def watched(seen: list[Any]) -> mock._patch_dict:  # pyright: ignore[reportPrivateUsage]
    """The engine in Python, whose cells can be looked at while it stands still."""
    engine = STREAM_ENGINES['wireworld']

    def start(circuit: Circuit) -> Any:
        seen.append(engine(circuit))
        return seen[-1]

    return mock.patch.dict(STREAM_ENGINES, wireworld=start)


def dots_of(circuit: Circuit, output: str) -> list[set[tuple[int, int]]]:
    """The cells of the lamps in the order of PIPS, without the wires that come to them."""
    outside = circuit.element.variants[0].outputs[output].at
    left, top = (a - b for a, b in zip(outside, circuit.pins[output].at, strict=True))
    lamps: list[tuple[int, int, set[tuple[int, int]]]] = []
    for part in circuit.parts:
        if part.name.startswith('Lamp'):
            x, y = part.at
            lamps.append((y, x, {(left + x + column, top + y + row) for column, row in part.variant.cells if row > 3}))
    return [ring for _, _, ring in sorted(lamps, key=lambda lamp: lamp[:2])]


def pips(grid: Grid, rings: list[set[tuple[int, int]]]) -> str:
    heads = {point for point, state in grid.items() if state == HEAD}
    dots = ''.join('#' if heads & ring else '.' for ring in rings)
    return f'{dots[:2]}/{dots[2:5]}/{dots[5:]}'


with subtest('example/device/dice/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Dice'], 'circuits')
    circuit = circuits[0]
    shape = circuit.element.variants[0]
    is_ok(len(shape.inputs), 0, 'no inputs')
    ok(0 < circuit.loop < TICK, 'the loops are faster than the clock')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the first ticks in {name}')

    # The lamps in the cells, in two rounds of the random bits.
    ticks = 2 * len(ROLLS)
    lamps = dots_of(circuit, 'C')
    is_ok(len(lamps), 7, 'lamps')
    step = 12
    grid = shape.cells
    faces: list[str] = []
    for _ in range(0, (ticks + 1) * TICK, step):
        faces.append(pips(grid, lamps))
        grid = grid.run(step)
    # While the lamps change, they may look like another face for a moment.
    lasting = [(dots, len(list(group)) * step) for dots, group in groupby(faces)]
    steady = [dots for dots, time in lasting if dots in PIPS.values() and time > TICK / 4]
    rolls = (ROLLS * 2).count('1')
    is_deeply_ok(steady, [PIPS[FACES[number % 6]] for number in range(rolls + 1)], 'each face as a whole, for a while')
    resting = [time for dots, time in lasting if dots in PIPS.values() and time > 4 * TICK]
    is_ok(len(resting), 2, 'it lies for a longer time in each round')

throw = load_module(EXAMPLE.sibling('throw.py'))

with subtest('example/device/dice/throw.py'):
    table = throw.table('Table')
    ok(table.loop <= throw.ROLL, 'the loop of the die is faster than the rolls')
    rings = dots_of(table, 'A')
    seen: list[Any] = []
    shown: list[int] = []
    lit: list[str] = []

    def look(face: int) -> None:
        shown.append(face)
        lit.append(pips(seen[0].grid, rings))

    with watched(seen):
        throw.throw(['0', '1', '1', '1', '1', '1', '1', '9', '99'], 'wireworld', look)
    is_deeply_ok(shown, [2, 6, 4, 5, 3, 1, 2, 5, 2], 'the faces')
    is_deeply_ok(lit, [PIPS[face] for face in shown], 'and the lamps show them when the die lies')

    # A hand that waits for 0, 1, 2 and so on, from one throw to the next one.
    times = (time for wait in count() for time in (100 * wait, 100 * wait + wait))
    shown.clear()
    throw.throw(['\n'] * 6, 'model', shown.append, lambda: next(times))
    is_deeply_ok(shown, [FACES[sum(range(number + 1)) % 6] for number in range(6)], 'the time tells how far it rolls')

done_testing()
