import re

from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld import CONDUCTOR, HEAD, TAIL, Circuit, Entity, Grid
from wireworld.element import Variant
from wireworld.font import write
from wireworld.golly import find_bgolly
from wireworld.library import TickerDisplay
from wireworld.library.composite.pixels import ORDER
from wireworld.library.composite.ticker import ticker_display
from wireworld.project import load_circuits, load_module
from wireworld.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'ticker', 'circuit.py')
TICK = 768

type Place = tuple[int, int]
type Pixels = dict[Place, set[tuple[int, int]]]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['python'])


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


def pixels(period: int) -> Pixels:
    """The cells of the pixels of a display. They are the same for all characters."""
    display = ticker_display(period, 'AB', TICK)
    x0, y0 = corner(display)
    parts = [part for part in display.parts if part.name.startswith('Pixel')]
    return {
        place: {(x0 + part.at[0] + x, y0 + part.at[1] + y) for x, y in part.variant.cells}
        for place, part in zip(ORDER, parts, strict=True)
    }


def lit(grid: Grid, places: Pixels, dx: int = 0, dy: int = 0) -> set[Place]:
    """The pixels of a display at this place with electrons."""
    heads = {point for point, state in grid.items() if state == HEAD}
    return {place for place, cells in places.items() if any((x + dx, y + dy) in heads for x, y in cells)}


def sent(shape: Variant, periods: list[int], period: int) -> Grid:
    """The cells with a wire to A, and signals on it that come in these periods."""
    grid = Grid(shape.cells)
    x, y = shape.inputs['A'].at
    grid.update({(x + step, y): CONDUCTOR for step in range(periods[-1] * period + 2)})
    for number in periods:
        grid[x + number * period, y] = HEAD
        grid[x + number * period + 1, y] = TAIL
    return grid


with subtest('A character is a moment'):
    characters = '0123456789ABCDE '
    for variant, period in enumerate((4, 6)):
        shape = Entity(TickerDisplay(characters)).element.variants[variant]
        places = pixels(period)
        is_deeply_ok(lit(shape.cells.run(500), places), set[Place](), 'dark without a signal')
        wrong = [
            character
            for number, character in enumerate(characters)
            if lit(fastest(sent(shape, [number], period), 1000), places) != set(write(character))
        ]
        is_deeply_ok(wrong, [], f'each one in its place of the round, period {period}')
        for name, engine in engines.items():
            # An 8 first, and a tick later a space or a 1.
            for number, character in ((15, ' '), (1, '1')):
                grid = sent(shape, [8, TICK // period + number], period)
                is_deeply_ok(lit(engine(grid, 1000), places), set(write('8')), f'8 in {name}')
                is_deeply_ok(lit(engine(grid, 1800), places), set(write(character)), f'and then {character!r}')

with subtest('Ticks'):
    for tick in (576, TICK, 1920):
        for variant, period in enumerate((4, 6)):
            shape = Entity(TickerDisplay('AB', tick)).element.variants[variant]
            is_ok(shape.delay['Y'], tick, f'{tick} generations, period {period}')
            (left, y), (right, same) = shape.outputs['Y'].at, shape.inputs['A'].at
            is_deeply_ok([right - left, same - y], [160, 0], 'displays touch each other')
    for variant in (0, 1):
        check_entity(lambda: Entity(TickerDisplay('AB')), variant, fastest)
        pass_ok(f'what comes out is what came in, variant {variant}')
    for tick in (384, 700, 2112):
        throws_ok(
            lambda tick=tick: TickerDisplay('AB', tick),
            re.compile('multiple of 192 from 576 to 1920'),
            f'a tick of {tick}',
        )
    throws_ok(lambda: TickerDisplay('A'), re.compile('2 to 16 characters'), 'too few characters')

module = load_module(EXAMPLE)

with subtest('example/ticker/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['Ticker'], 'circuits')
    circuit = module.circuit
    start = circuit.element.variants[0].cells
    left, top = corner(circuit)
    displays = sorted(part.at for part in circuit.parts if part.name.startswith('TickerDisplay'))
    places = pixels(6)
    if len(engines) > 1:
        is_ok(fastest(start, 2000), start.run(2000), 'the same cells in both engines')

    text = module.TEXT.ljust(module.LETTERS)
    # The first letter is complete then. The next one is already on its way in the display.
    grid = fastest(start, module.ROUND + 1000)
    wrong: list[str] = []
    full = grid
    for tick in range(module.LETTERS + len(displays)):
        # The one at the right has the newest letter, and at the start there are none yet.
        numbers = range(tick - len(displays) + 1, tick + 1)
        wanted = [set(write(text[number % len(text)])) if number >= 0 else set[Place]() for number in numbers]
        if [lit(grid, places, left + x, top + y) for x, y in displays] != wanted:
            wrong.append(f'tick {tick}')
        if tick == len(displays):
            full = grid
        grid = fastest(grid, TICK)
        if tick == len(displays) + module.LETTERS - 1:
            is_ok(grid, full, 'after 16 letters it begins anew')
    is_deeply_ok(wrong, [], 'the text runs to the left')

done_testing()
