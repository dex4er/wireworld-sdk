from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Grid
from wirematrix.font import write
from wirematrix.golly import find_bgolly
from wirematrix.library.composite.pixels import ORDER, character_display
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES

EXAMPLE = curfile().dirname().sibling('example', 'device', 'sign', 'circuit.py')
TICK = 3072
# A round of the memory in a display.
ROUND = 96
# So many rounds after the tick the last one of 5 letters is complete.
SETTLED = 20

type Cells = set[tuple[int, int]]
type Place = tuple[int, int]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])


def corner(circuit: Circuit) -> tuple[int, int]:
    """Where the origin of a circuit is in its cells, as its wires may go beyond the elements."""
    cells = circuit.element.variants[0].cells
    everything = [(part.at[0] + x, part.at[1] + y) for part in circuit.parts for x, y in part.variant.cells]
    return next(
        (left, top)
        for left in range(200)
        for top in range(200)
        if all((left + x, top + y) in cells for x, y in everything)
    )


# The displays differ only in their electrons, so one tells where the pixels of all of them are.
display = character_display(6, 'AB')
x0, y0 = corner(display)
PIXELS = {
    place: {(x0 + part.at[0] + x, y0 + part.at[1] + y) for x, y in part.variant.cells}
    for place, part in zip(ORDER, (part for part in display.parts if part.name.startswith('Pixel')), strict=True)
}


def screens(circuit: Circuit) -> list[dict[Place, Cells]]:
    """The cells of the pixels of each display, by their columns and rows."""
    left, top = corner(circuit)
    corners = [
        (left + part.at[0], top + part.at[1]) for part in circuit.parts if part.name.startswith('CharacterDisplay')
    ]
    return [{place: {(x + dx, y + dy) for x, y in cells} for place, cells in PIXELS.items()} for dx, dy in corners]


def lit(grid: Grid, shown: list[dict[Place, Cells]]) -> list[set[Place]]:
    """The pixels with electrons, for each display."""
    heads = {point for point, state in grid.items() if state == HEAD}
    return [{place for place, cells in places.items() if heads & cells} for places in shown]


def letters(word: str) -> list[set[Place]]:
    return [set(write(letter)) for letter in word]


module = load_module(EXAMPLE)
start = module.circuit.element.variants[0].cells

with subtest('example/device/sign/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['Sign'], 'circuits')
    settled = fastest(start, 2 * TICK)
    is_ok(fastest(settled, 2 * TICK), settled, 'after two words it begins anew')
    if len(engines) > 1:
        is_ok(settled, start.run(2 * TICK), 'the same cells in both engines')

with subtest('The words change'):
    shown = screens(module.circuit)
    # The bit of the next word leaves the flip-flop at the end of each tick.
    grid = start.run(TICK // 2)
    is_deeply_ok(lit(grid, shown), letters('HELLO'), 'the first one is there from the start')
    for word in ('WORLD', 'HELLO'):
        during = [lit(grid, shown)]
        for _ in range(SETTLED):
            grid = grid.run(ROUND)
            during.append(lit(grid, shown))
        is_deeply_ok(during[-1], letters(word), word)
        twice = [
            f'{number} {place}'
            for number in range(len(word))
            for place in ORDER
            if sum((place in a[number]) != (place in b[number]) for a, b in zip(during, during[1:], strict=False)) > 1
        ]
        is_deeply_ok(twice, [], 'and no pixel changes twice on the way')
        grid = grid.run(TICK - SETTLED * ROUND)
        is_deeply_ok(lit(grid, shown), letters(word), 'it stays until the next tick')

with subtest('The longest words'):
    circuit = module.sign('Sign', 'WE ARE', 'OPEN 24H')
    shown = screens(circuit)
    grid = circuit.element.variants[0].cells
    for word in ('WE ARE  ', 'OPEN 24H', 'WE ARE  '):
        grid = fastest(grid, TICK // 2 if grid is circuit.element.variants[0].cells else TICK)
        is_deeply_ok(lit(grid, shown), letters(word), word)

done_testing()
