import re

from Pyjo.Test import *

from wirematrix import CONDUCTOR, HEAD, TAIL, Circuit, Entity, Grid
from wirematrix.element import Variant
from wirematrix.font import write
from wirematrix.golly import find_bgolly
from wirematrix.library import CharacterDisplay, Pixel, PixelDisplay
from wirematrix.library.composite.pixels import ORDER, character_display, pin, pixel_display
from wirematrix.verify import ENGINES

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


def fed(shape: Variant, names: list[str], period: int, time: int) -> Grid:
    """The cells with signals on these inputs for so many generations."""
    grid = Grid(shape.cells)
    for name, port in shape.inputs.items():
        (x, y), (dx, dy) = port.at, port.facing
        wire = [(x + dx * step, y + dy * step) for step in range(time + 2)]
        grid.update(dict.fromkeys(wire, CONDUCTOR))
        for step in range(0, time, period) if name in names else ():
            grid[wire[step]], grid[wire[step + 1]] = HEAD, TAIL
    return grid


with subtest('Pixel'):
    for rows in (1, 2, 5, 8):
        shape = Entity(Pixel(rows)).element.variants[0]
        columns, lines = ([point[axis] for point in shape.cells if point[0] > 0] for axis in (0, 1))
        size = (max(columns) - min(columns) + 1, max(lines) - min(lines) + 1)
        is_ok(size, (4 * rows - 1, 4 * rows - 1), f'{rows} rows: a square')
        for period in (3, 4, 6):
            grid = fed(shape, ['A'], period, 600)
            inside = [state for (x, _), state in grid.run(590).items() if x > 0]
            share = inside.count(HEAD) / len(inside)
            ok(abs(share - 1 / period) < 0.3 / rows, f'full of signals {period} apart')
            ok(HEAD not in grid.run(600 + 8 * rows * rows).values(), 'and dark after them')
    throws_ok(lambda: Pixel(0), re.compile('at least 1 row'), 'no rows')

with subtest('PixelDisplay'):
    ok(all(shape.width < 160 for shape in Entity(PixelDisplay).element.variants), 'narrow enough for a row')
    for variant, doubled in enumerate((True, False)):
        shape = Entity(PixelDisplay).element.variants[variant]
        places = pixels(pixel_display(doubled), 'D0', shape.inputs['D0'].at)
        ok(all(cells <= shape.cells.keys() for cells in places.values()), 'the pixels are where they are looked for')
        period = 6 if doubled else 4
        time = 720
        wrong = [
            place
            for place in ORDER
            if lit(fastest(fed(shape, [pin(*place)], period, time), time - 12), places, period) != {place}
        ]
        is_deeply_ok(wrong, [], f'each input lights its pixel, period {period}')
        for name, engine in engines.items():
            for letter in 'R%':
                wanted = set(write(letter))
                grid = fed(shape, [pin(*place) for place in wanted], period, time)
                is_deeply_ok(lit(engine(grid, time - 12), places, period), wanted, f'{letter} in {name}')

with subtest('CharacterDisplay'):
    text = '0123456789ABCDEF'
    for variant, period in enumerate((4, 6)):
        shape = Entity(CharacterDisplay(text)).element.variants[variant]
        places = pixels(character_display(period, text), 'B1', shape.inputs['B1'].at)
        ok(all(cells <= shape.cells.keys() for cells in places.values()), 'the pixels are where they are looked for')
        is_deeply_ok(lit(shape.cells, places, period), set(write('0')), 'it shows the first one at the start')
        time = 1800
        for name, engine in engines.items():
            # The pattern for Golly is large to write. In these four each bit is on and off.
            numbers = [1, 2, 4, 12] if name == 'bgolly' else range(16)
            wrong = [
                text[number]
                for number in numbers
                if lit(
                    engine(
                        fed(shape, [f'B{2**bit}' for bit in range(4) if number >> bit & 1], period, time), time - 12
                    ),
                    places,
                    period,
                )
                != set(write(text[number]))
            ]
            is_deeply_ok(wrong, [], f'the characters in {name}, period {period}')
    for count in (2, 4, 8, 16):
        widths = [shape.width for shape in Entity(CharacterDisplay(text[:count])).element.variants]
        ok(max(widths) < 160, f'{count} characters: narrow enough for a row')
    is_deeply_ok(list(Entity(CharacterDisplay('+-')).input), ['B1'], 'two characters need one bit')
    is_deeply_ok(list(Entity(CharacterDisplay('+-*')).input), ['B1', 'B2'], 'and three need two')
    throws_ok(lambda: CharacterDisplay('A'), re.compile('2 to 16 characters, not 1'), 'too few')
    throws_ok(lambda: CharacterDisplay('A' * 17), re.compile('2 to 16 characters, not 17'), 'too many')
    throws_ok(lambda: CharacterDisplay('AĄ'), re.compile('no letters for'), 'not in the font')

done_testing()
