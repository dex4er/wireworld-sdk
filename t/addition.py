from itertools import pairwise

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Grid
from wirematrix.golly import find_bgolly
from wirematrix.library.composite.seven_segment import LIT, display_for_6
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'device', 'addition', 'circuit.py')
TICK = 1632
COUNT = 11
# How often the bars are looked at.
EVERY = 48

type Cells = set[tuple[int, int]]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])
module = load_module(EXAMPLE)
signs = {''.join(sorted(bar for bar in LIT if f'{number:X}' in LIT[bar])): number for number in range(16)}


def bars(circuit: Circuit) -> list[dict[str, Cells]]:
    """The cells of each bar of the displays in the circuit, from the left to the right."""
    pin, port = circuit.pins['S'].at, circuit.element.variants[0].outputs['S'].at
    inside = display_for_6()
    first = inside.pins['B1'].at
    # The order in which the display adds them.
    parts = [part for part in inside.parts if part.name.startswith('Bar')]
    found: list[dict[str, Cells]] = []
    for display in (part for part in circuit.parts if part.name.startswith('SevenSegment')):
        left, top = (display.ports['B1'].at[axis] + port[axis] - pin[axis] - first[axis] for axis in (0, 1))
        found.append(
            {
                letter: {(left + part.at[0] + x, top + part.at[1] + y) for x, y in part.variant.cells}
                for letter, part in zip('FGEDABC', parts, strict=True)
            }
        )
    return found


def lit(grid: Grid, displays: list[dict[str, Cells]]) -> list[str]:
    """The bars of each display with electrons, which are 3 generations apart."""
    heads: set[tuple[int, int]] = set()
    for _ in range(3):
        heads |= {point for point, state in grid.items() if state == HEAD}
        grid = grid.run(1)
    return [''.join(sorted(letter for letter, place in display.items() if heads & place)) for display in displays]


def watch(sums: list[tuple[int, int]]) -> list[list[str]]:
    """What the displays show in the cells, for a whole round of the sums, from the third tick on."""
    circuit = module.addition('Watched', sums)
    displays = bars(circuit)
    grid = circuit.element.variants[0].cells.run(2 * TICK)
    seen: list[list[str]] = []
    for _ in range(COUNT * TICK // EVERY):
        seen.append(lit(grid, displays))
        grid = grid.run(EVERY)
    return seen


with subtest('example/device/addition/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['Addition'], 'circuits')
    circuit = circuits[0]
    sums = module.read(module.SUMS)
    is_deeply_ok(module.results(circuit), [one + two for one, two in sums], 'the sums that leave the adder')
    check_entity(lambda: circuit, engine=fastest)
    pass_ok('and the same in the cells')
    start = circuit.element.variants[0].cells.run(2 * TICK)
    for name, engine in engines.items():
        is_ok(engine(start, COUNT * TICK), start, f'after {COUNT} sums it begins anew in {name}')

# After 7 comes 8 and after 5 comes 10, so many bits change at once, and a display that looks just then finds something else.
worst = [7, 8, 5, 10, 3, 12, 1, 14, 0, 15, 6]
for title, sums in (
    ('The sums of the example', module.read(module.SUMS)),
    ('A alone', [(number, 0) for number in worst]),
    ('B alone', [(0, number) for number in worst]),
):
    with subtest(title):
        seen = watch(sums)
        numbers = [[one, two, one + two] for one, two in sums]
        # The sum is complete when the next tick is on its way already, just before the digit of A changes again.
        last = [seen[((tick + 1) * TICK + 240) % (COUNT * TICK) // EVERY] for tick in range(COUNT)]
        found = [[signs.get(shown) for shown in displays] for displays in last]
        is_deeply_ok(found, numbers[2:] + numbers[:2], 'both numbers and their sum, one after another')
        for name, place in (('A', 0), ('B', 1), ('the sum', 2)):
            # A wrong digit between two right ones would change more bars than there is need for.
            changed = [
                sum(len(set(one[place]) ^ set(two[place])) for one, two in pairwise([*row, row[0]]))
                for row in (seen, last)
            ]
            is_ok(changed[0], changed[1], f'no bar of {name} changes in vain')

with subtest('The signs'):
    circuit = module.circuit
    left, top = (circuit.element.variants[0].outputs['S'].at[axis] - circuit.pins['S'].at[axis] for axis in (0, 1))
    grids = [circuit.element.variants[0].cells.run(time) for time in (0, 3, 300)]
    for name in ('Plus', 'Equals'):
        part = next(part for part in circuit.parts if part.name == name)
        place = {(left + part.at[0] + x, top + part.at[1] + y) for x, y in part.variant.cells}
        heads = [{point for point in place if grid.get(point) == HEAD} for grid in grids]
        ok(len(heads[0]) * 3 >= len(place) - 20, f'{name}: a third of the cells are heads')
        ok(heads[0] == heads[1] == heads[2], 'from the start on')

with subtest('What is typed'):
    is_deeply_ok(module.read('a+5 1+1')[:3], [(10, 5), (1, 1), (0, 0)], 'two sums and zeros after them')
    for text in ('', '1+', '8+8', '10+1', ' '.join(['1+1'] * 12)):
        is_ok(module.read(text), None, f'not "{text[:10]}"')

done_testing()
