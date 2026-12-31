from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld import HEAD, Circuit, Entity
from wireworld.golly import find_bgolly
from wireworld.project import load_circuits, load_module
from wireworld.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'seven-segment', 'circuit.py')
TICK = 768
RHYTHM = 6
# The bars in the order of the drawings below, from the top to the bottom.
SIGNS = """
 _     _  _     _  _  _  _  _  _     _     _  _
| |  | _| _||_||_ |_   ||_||_||_||_ |   _||_ |_
|_|  ||_  _|  | _||_|  ||_| _|| ||_||_ |_||_ |
"""

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['python'])


def bars(circuit: Circuit) -> dict[str, set[tuple[int, int]]]:
    """The cells of each bar, by the place of the bar on the display."""
    parts = [part for part in circuit.parts if part.name.startswith('Bar')]
    cells = circuit.element.variants[0].cells
    x0, y0, _, _ = cells.bounds()
    everything = [(part.at[0] + x, part.at[1] + y) for part in circuit.parts for x, y in part.variant.cells]
    # The clock is the leftmost thing, and only wires are above the counter.
    left = x0 - min(x for x, _ in everything)
    top = next(
        top
        for top in range(y0 - min(y for _, y in everything), 100)
        if all((left + x, top + y) in cells for x, y in everything)
    )
    places: dict[tuple[int, int], set[tuple[int, int]]] = {}
    for part in parts:
        x, y = part.at
        places[x, y] = {(left + x + column, top + y + row) for column, row in part.variant.cells}
    # From the top to the bottom, and from the left to the right.
    order = sorted(places, key=lambda place: (place[1], place[0]))
    return {name: places[place] for name, place in zip('AFBGECD', order, strict=True)}


def wanted(number: int) -> str:
    """The bars of a number, from the drawings."""
    rows = [f'{row:<48}'[3 * number : 3 * number + 3] for row in SIGNS.split('\n')[1:4]]
    seen = {
        'A': rows[0][1],
        'F': rows[1][0],
        'G': rows[1][1],
        'B': rows[1][2],
        'E': rows[2][0],
        'D': rows[2][1],
        'C': rows[2][2],
    }
    return ''.join(sorted(letter for letter, sign in seen.items() if sign != ' '))


with subtest('example/seven-segment/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['SevenSegment'], 'circuits')
    circuit = circuits[0]
    start = circuit.element.variants[0].cells
    for name, engine in engines.items():
        # There is no output to compare, so the cells of both engines are.
        is_ok(engine(start, 16 * TICK), start.run(16 * TICK), f'the same cells in {name}')

    places = bars(circuit)
    is_ok(len({point for place in places.values() for point in place}), 7 * 242, 'seven bars apart')
    # The last digit has just become complete at the first moment, and at the second one the next digit is about to come.
    for moment in (775, 1180):
        seen: list[str] = []
        grid = start.run(moment)
        for _ in range(17):
            lit: set[str] = set()
            for _ in range(RHYTHM):
                heads = {point for point, state in grid.items() if state == HEAD}
                lit |= {letter for letter, place in places.items() if heads & place}
                grid = grid.run(1)
            seen.append(''.join(sorted(lit)))
            grid = grid.run(TICK - RHYTHM)
        is_deeply_ok(
            seen, [wanted(number % 16) for number in range(1, 18)], f'the digits, {moment} generations after the tick'
        )

    settled = start.run(2 * TICK)
    is_ok(settled.run(16 * TICK), settled, 'and then it begins anew')

with subtest('Stage'):
    module = load_module(EXAMPLE)
    for weight in (1, 2, 4, 8):
        check_entity(lambda weight=weight: module.late(weight), engine=fastest)
        pass_ok(f'the cells for {weight}')
        # The pulse alone, and then with the bit.
        times: list[int] = []
        for names in (['P'], ['P', 'B']):
            simulation = module.late(weight).simulate()
            simulation.send(*names, at=0)
            simulation.run(200)
            times += simulation.history['Y']
        is_ok(times[1] - times[0], weight * RHYTHM, f'the pulse waits for {weight} steps')

with subtest('Parts of the display'):
    parts = load_module(EXAMPLE.sibling('bar.py'))
    for name, engine in engines.items():
        check_entity(lambda: Entity(parts.Doubler()), engine=engine)
        pass_ok(f'the doubler in {name}')
    for wires in (2, 4, 8, 16):
        shape = parts.Bar(40, wires).element.variants[0]
        is_ok(sum(x == 20 for x, _ in shape.cells), wires, f'{wires} wires side by side')
        x, y = shape.inputs['A'].at
        grid = shape.cells
        grid[x, y] = HEAD
        electrons = [sum(state == HEAD for state in grid.run(time).values()) for time in range(41)]
        is_ok(max(electrons), wires, 'an electron in each of them')
        is_ok((electrons[39], electrons[40]), (1, 0), 'they meet at the other end and are gone')

done_testing()
