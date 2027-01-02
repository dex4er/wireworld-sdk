from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Entity, Grid
from wirematrix.golly import find_bgolly
from wirematrix.library import PriorityEncoder
from wirematrix.library.composite.seven_segment import LIT, display_for_6
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'cpu', 'interrupt', 'circuit.py')
TICK = 768

type Cells = set[tuple[int, int]]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])


def bars(circuit: Circuit) -> dict[str, Cells]:
    """The cells of each bar of the display in the circuit."""
    display = next(part for part in circuit.parts if part.name == 'SevenSegment')
    pin, port = circuit.pins['V'].at, circuit.element.variants[0].outputs['V'].at
    inside = display_for_6()
    first = inside.pins['B1'].at
    left, top = (display.B1.at[axis] + port[axis] - pin[axis] - first[axis] for axis in (0, 1))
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


def watch(circuit: Circuit, ticks: int, every: int) -> list[list[str]]:
    """The bars of the display in the cells, for each tick. The change of the digit is in the middle of a tick."""
    places = bars(circuit)
    grid = circuit.element.variants[0].cells.run(TICK // 2)
    seen: list[list[str]] = []
    for _ in range(ticks):
        during: list[str] = []
        for _ in range(TICK // every):
            grid = grid.run(every)
            during.append(lit(grid, places))
        seen.append(during)
    return seen


def twice(seen: list[list[str]]) -> list[str]:
    """The bars that change more than once in a tick, so there is a wrong digit for a moment."""
    return [
        bar
        for during in seen
        for bar in LIT
        if sum((bar in one) != (bar in two) for one, two in zip(during, during[1:], strict=False)) > 1
    ]


# Who calls in each tick, from the table in the script, and who is heard.
calls = [[device for device in range(4) if tick >> (3 - device) & 1] for tick in range(16)]
heard = [max(calling, default=0) for calling in calls]

if __name__ == '__main__':
    module = load_module(EXAMPLE)
    circuit = module.circuit

    with subtest('example/cpu/interrupt/circuit.py'):
        is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['Interrupt'], 'circuits')
        encoder = next(part for part in circuit.parts if part.name == 'PriorityEncoder')
        ok(encoder.variant.width == Entity(PriorityEncoder).element.variants[0].height, 'the small encoder')
        story = [line.split()[1:] for line in (module.__doc__ or '').splitlines() if line.startswith('    display    ')]
        is_deeply_ok(story, [[str(number) for number in heard]], 'the numbers in the comment')

    with subtest('The lamps'):
        simulation = circuit.simulate()
        for tick in range(18):
            simulation.run((tick + 1) * TICK - simulation.time)
            shows = simulation.shows
            now = calls[tick + 1 & 15]
            is_deeply_ok([device for device in range(4) if shows[str(device)]], now, f'tick {tick + 1}: {now} call')
            is_ok(shows['SevenSegment'], str(heard[tick + 1 & 15]), 'the highest one is heard')
            is_ok(shows['CALL'], bool(now), 'and somebody calls')

    with subtest('The display'):
        seen = watch(circuit, 17, 48)
        digits = [''.join(sorted(bar for bar in LIT if str(number) in LIT[bar])) for number in heard]
        is_deeply_ok([during[-1] for during in seen], [digits[tick + 1 & 15] for tick in range(17)], 'the digits')
        is_deeply_ok(twice(seen), [], 'and no wrong one between them')

    with subtest('Cells'):
        for name, engine in engines.items():
            check_entity(lambda: circuit, engine=engine)
            pass_ok(f'the first signals in {name}')
        start = circuit.element.variants[0].cells.run(2 * TICK)
        is_ok(fastest(start, 16 * TICK), start, 'after 16 ticks it begins anew')

    done_testing()
