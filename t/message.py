from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Grid
from wirematrix.golly import find_bgolly
from wirematrix.library.composite.seven_segment import LIT, display_for_6
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES

EXAMPLE = curfile().dirname().sibling('example', 'device', 'message', 'circuit.py')
TICK = 768
LETTERS = 8

type Cells = set[tuple[int, int]]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])


def bars(circuit: Circuit) -> dict[str, Cells]:
    """The cells of each bar of the display in the circuit."""
    cells = circuit.element.variants[0].cells
    # There are no pins to compare, and the wires may go beyond the elements.
    everything = [(part.at[0] + x, part.at[1] + y) for part in circuit.parts for x, y in part.variant.cells]
    left, top = next(
        (left, top)
        for left in range(100)
        for top in range(100)
        if all((left + x, top + y) in cells for x, y in everything)
    )
    display = next(part for part in circuit.parts if part.name == 'SevenSegment')
    inside = display_for_6()
    first = inside.pins['B1'].at
    left, top = left + display.B1.at[0] - first[0], top + display.B1.at[1] - first[1]
    # The order in which the display adds them.
    parts = [part for part in inside.parts if part.name.startswith('Bar')]
    return {
        letter: {(left + part.at[0] + x, top + part.at[1] + y) for x, y in part.variant.cells}
        for letter, part in zip('FGEDABC', parts, strict=True)
    }


def lit(grid: Grid, places: dict[str, Cells]) -> str:
    """The bars with electrons, which are 3 generations apart."""
    seen: set[str] = set()
    for _ in range(3):
        heads = {point for point, state in grid.items() if state == HEAD}
        seen |= {letter for letter, place in places.items() if heads & place}
        grid = grid.run(1)
    return ''.join(sorted(seen))


module = load_module(EXAMPLE)
signs = {''.join(sorted(bar for bar in LIT if f'{number:X}' in LIT[bar])): f'{number:X}' for number in range(16)}

with subtest('example/device/message/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['Message'], 'circuits')
    start = module.circuit.element.variants[0].cells
    for name, engine in engines.items():
        # There is no output to compare, so the cells of both engines are.
        is_ok(engine(start, LETTERS * TICK), start.run(LETTERS * TICK), f'the same cells in {name}')
    settled = fastest(start, 2 * TICK)
    is_ok(fastest(settled, LETTERS * TICK), settled, 'after 8 letters it begins anew')

for text, shown in (
    ('DEADC0DE', 'DEADC0DE'),
    ('C0FFEE', 'C0FFEEEE'),
    ('12345678', '12345678'),
    ('9ab', '9ABBBBBB'),
    ('F', 'FFFFFFFF'),
):
    with subtest(f'The word {text}'):
        circuit = module.message('Message', text)
        places = bars(circuit)
        every = 48
        # Each part ends just before the letter begins to change.
        grid = circuit.element.variants[0].cells.run(TICK // 3)
        found = ''
        twice: list[str] = []
        for number in range(LETTERS + 1):
            during: list[str] = []
            for _ in range(TICK // every):
                grid = grid.run(every)
                during.append(lit(grid, places))
            found += signs.get(during[-1], '?')
            # At the start the first letter comes at any point of the round of the display, so a wrong one is possible.
            twice += [
                bar
                for bar in LIT
                if number > 0
                and sum((bar in one) != (bar in two) for one, two in zip(during, during[1:], strict=False)) > 1
            ]
        is_ok(found, shown + shown[0], 'the letters on the display')
        is_deeply_ok(twice, [], 'and no wrong one between them')

done_testing()
