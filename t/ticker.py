import re
from typing import Any
from unittest import mock

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import CONDUCTOR, HEAD, TAIL, Circuit, Entity, Grid
from wirematrix.element import Variant
from wirematrix.font import write
from wirematrix.golly import find_bgolly
from wirematrix.library import TickerDisplay
from wirematrix.library.composite.pixels import ORDER
from wirematrix.library.composite.ticker import ticker_display
from wirematrix.project import load_circuits, load_module
from wirematrix.stream import STREAM_ENGINES
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'device', 'ticker', 'circuit.py')
TICK = 768

type Place = tuple[int, int]
type Pixels = dict[Place, set[tuple[int, int]]]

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


def watched(seen: list[Any]) -> mock._patch_dict:  # pyright: ignore[reportPrivateUsage]
    """The engine of Golly, whose cells can be looked at while it stands still."""
    engine = STREAM_ENGINES['bgolly']

    def start(circuit: Circuit) -> Any:
        seen.append(engine(circuit))
        return seen[-1]

    return mock.patch.dict(STREAM_ENGINES, bgolly=start)


def now(runner: Any, points: list[tuple[int, int]]) -> Grid:
    """What is in these cells while the engine stands still."""
    return Grid(zip(points, runner.session.run(0, [], points), strict=True))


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

with subtest('example/device/ticker/circuit.py'):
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

news = load_module(EXAMPLE.sibling('news.py'))

with subtest('example/device/ticker/news.py'):
    if not find_bgolly():
        skip('no bgolly', 2)
    else:
        lines = ['HELLO', 'WORLD!', 'A']
        places = pixels(6)
        circuit = news.news('News', module.alphabet(news.KNOWN))
        left, top = corner(circuit)
        displays = sorted(part.at for part in circuit.parts if part.name.startswith('TickerDisplay'))
        corners = [(left + x, top + y) for x, y in displays]
        points = [(x + dx, y + dy) for dx, dy in corners for cells in places.values() for x, y in cells]
        seen: list[Any] = []
        gone: list[str] = []
        standing: list[list[set[Place]]] = []

        def look(text: str) -> None:
            gone.append(text)
            # At the end the engine is closed already.
            if len(gone) > len(lines):
                return
            grid = now(seen[0], points)
            standing.append([lit(grid, places, dx, dy) for dx, dy in corners])

        with watched(seen):
            news.run([f'{line}\n' for line in lines], news.KNOWN, 'bgolly', look)
        is_deeply_ok(gone, ['', 'HELLO ', 'WO', 'RLD! A '], 'what has left the row after each line, and at the end')
        # The space behind a line is on its way, and nobody sees it yet.
        ends = [' '.join(lines[: number + 1]).rjust(len(displays))[-len(displays) :] for number in range(len(lines))]
        is_deeply_ok(
            standing, [[set(write(letter)) for letter in end] for end in ends], 'whole letters at the end of a line'
        )

done_testing()
