from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Grid
from wirematrix.font import write
from wirematrix.golly import find_bgolly
from wirematrix.library.composite.pixels import ORDER, character_display
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES

EXAMPLE = curfile().dirname().sibling('example', 'device', 'text')
# The scripts with the names of their circuits and the distances between two signals.
SCRIPTS = (('circuit.py', 'Text', 6), ('period4.py', 'TextFor4', 4))
TICK = 1536
LETTERS = 16

type Cells = set[tuple[int, int]]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])


def pixels(circuit: Circuit, name: str, at: tuple[int, int]) -> dict[tuple[int, int], Cells]:
    """The cells of each pixel of a display, by its column and row, when the pin of this name is at this place."""
    x0, y0 = circuit.pins[name].at
    left, top = at[0] - x0, at[1] - y0
    # In the order in which the display adds them.
    parts = [part for part in circuit.parts if part.name.startswith('Pixel')]
    return {
        place: {(left + part.at[0] + x, top + part.at[1] + y) for x, y in part.variant.cells}
        for place, part in zip(ORDER, parts, strict=True)
    }


def lit(grid: Grid, places: dict[tuple[int, int], Cells], generations: int = 3) -> set[tuple[int, int]]:
    """The pixels with electrons in one of the next generations."""
    seen: set[tuple[int, int]] = set()
    for _ in range(generations):
        heads = {point for point, state in grid.items() if state == HEAD}
        seen |= {place for place, cells in places.items() if heads & cells}
        grid = grid.run(1)
    return seen


for script, title, period in SCRIPTS:
    module = load_module(EXAMPLE.child(script))

    with subtest(f'example/device/text/{script}'):
        is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child(script))], [title], 'circuits')
        start = module.circuit.element.variants[0].cells
        for name, engine in engines.items():
            # There is no output to compare, so the cells of both engines are.
            is_ok(engine(start, LETTERS * TICK), start.run(LETTERS * TICK), f'the same cells in {name}')
        settled = fastest(start, 2 * TICK)
        is_ok(fastest(settled, LETTERS * TICK), settled, 'after 16 letters it begins anew')

    for text in ('HELLO WIREWORLD', '+-*/=?!#$%&@<>()'):
        with subtest(f'The text {text}, period {period}'):
            circuit = module.message(title, text)
            text = text.ljust(LETTERS)
            cells = circuit.element.variants[0].cells
            # The wires may go beyond the elements, so their place is looked for.
            everything = [(part.at[0] + x, part.at[1] + y) for part in circuit.parts for x, y in part.variant.cells]
            left, top = next(
                (left, top)
                for left in range(100)
                for top in range(100)
                if all((left + x, top + y) in cells for x, y in everything)
            )
            port = next(part for part in circuit.parts if part.name == 'CharacterDisplay').B1.at
            places = pixels(character_display(period, text), 'B1', (left + port[0], top + port[1]))
            every = 16 * period
            # Each part ends in the middle of the time in which a letter stands still.
            grid = cells.run(TICK // 2)
            wrong: list[str] = []
            twice: list[str] = []
            still: list[int] = []
            for number in range(LETTERS + 1):
                during: list[set[tuple[int, int]]] = []
                for _ in range(TICK // every):
                    grid = grid.run(every)
                    during.append(lit(grid, places))
                letter = text[(number + 1) % LETTERS]
                wrong += [letter] if during[-1] != set(write(letter)) else []
                twice += [
                    f'{letter} {place}'
                    for place in ORDER
                    if sum((place in one) != (place in two) for one, two in zip(during, during[1:], strict=False)) > 1
                ]
                still.append(sum(one == during[-1] for one in during) * every)
            is_deeply_ok(wrong, [], 'the letters on the display')
            is_deeply_ok(twice, [], 'and no pixel changes twice between them')
            ok(min(still) >= 600, f'each one stands still for {min(still)} generations or more')

            # Golly skips generations when it runs faster, mostly powers of 8. All of them are multiples of 4, and none is one of 3 or 6.
            screen = set[tuple[int, int]]().union(*places.values())
            later = (fastest(grid, step) for step in (8, 64))
            changed = [any(grid[point] != other[point] for point in screen) for other in later]
            is_deeply_ok(changed, [period != 4] * 2, 'whether the light moves in every 8th and 64th generation')

done_testing()
