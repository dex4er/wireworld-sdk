from itertools import pairwise

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Grid
from wirematrix.golly import find_bgolly
from wirematrix.library.composite.seven_segment import LIT, display_for_6
from wirematrix.project import load_circuits
from wirematrix.verify import ENGINES

EXAMPLE = curfile().dirname().sibling('example', 'sequential', 'decade-counter')
TICK = 768
DIGITS = 10
# How often the bars are looked at.
EVERY = 48

type Cells = set[tuple[int, int]]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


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


# Where a tick is looked at from: with the reset the number comes later, and the light with it.
for script, title, begin in (
    ('circuit.py', 'DecadeCounter', TICK // 2),
    ('reset.py', 'DecadeWithReset', 3 * TICK // 4),
):
    circuits = load_circuits(EXAMPLE.child(script))
    circuit = circuits[0]
    start = circuit.element.variants[0].cells
    settled = start.run(2 * TICK)

    with subtest(f'{script}: the counter'):
        is_deeply_ok([circuit.name for circuit in circuits], [title], 'circuits')
        for name, engine in engines.items():
            # There is no output to compare, so the cells of both engines are.
            is_ok(engine(start, 2 * TICK), settled, f'the same cells in {name}')
        ok(circuit.loop < TICK, f'the state is back at the gates in {circuit.loop} generations, before the next tick')
        # A round turns over some FlipFlopT inside once, so the electrons are the same only after two.
        later = settled.run(DIGITS * TICK)
        ok(later != settled, 'after 10 digits other electrons are in the flip-flops')
        is_ok(later.run(DIGITS * TICK), settled, 'and after 20 everything begins anew')

    with subtest(f'{script}: the display'):
        places = bars(circuit)
        signs = {''.join(sorted(bar for bar in LIT if str(number) in LIT[bar])): number for number in range(DIGITS)}
        grid = settled.run(begin)
        seen: list[str] = []
        for _ in range((DIGITS + 1) * TICK // EVERY):
            seen.append(lit(grid, places))
            grid = grid.run(EVERY)
        found: list[int | None] = []
        for tick in range(DIGITS + 1):
            during = seen[tick * TICK // EVERY : (tick + 1) * TICK // EVERY]
            changes = [sum((bar in one) != (bar in two) for one, two in pairwise(during)) for bar in LIT]
            ok(max(changes) <= 1, f'tick {tick}: no bar changes twice')
            found.append(signs.get(during[-1]))
        is_deeply_ok(found, [3, 4, 5, 6, 7, 8, 9, 0, 1, 2, 3], 'after 9 comes 0')

done_testing()
