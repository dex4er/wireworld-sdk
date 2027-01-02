from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Entity, Grid
from wirematrix.golly import find_bgolly
from wirematrix.library import SevenSegment
from wirematrix.library.composite.seven_segment import LIT, display_for_6
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, bench, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'device', 'adding-machine', 'circuit.py')
TICK = 768

type Cells = set[tuple[int, int]]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])


def bars(circuit: Circuit) -> dict[str, Cells]:
    """The cells of each bar of the display in the circuit."""
    display = next(part for part in circuit.parts if part.name == 'SevenSegment')
    pin, port = circuit.pins['Q'].at, circuit.element.variants[0].outputs['Q'].at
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


module = load_module(EXAMPLE)
signs = {''.join(sorted(bar for bar in LIT if f'{number:X}' in LIT[bar])): number for number in range(16)}

with subtest('example/device/adding-machine/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE)], ['AddingMachine'], 'circuits')
    ok(Entity(SevenSegment).element.variants[1].clocked, 'the display works in periods')

for step in (3, 1, -1, 7, 0):
    with subtest(f'{step:+}'):
        circuit = module.machine('Machine', step)
        shape = circuit.element.variants[0]
        expected = [number * step % 16 for number in range(18)]
        is_deeply_ok(module.results(circuit, 18), expected, 'the numbers in the simulation')

        # The numbers that leave the register, in the cells, for longer than the check does it.
        simulation = circuit.simulate()
        simulation.run(6 * TICK)
        fired = bench(shape, [{}], 6, 6 * TICK, fastest).fired
        is_deeply_ok(fired['Q'], simulation.history['Q'], 'the signals in the cells')

        seen = watch(circuit, 18 if step in (3, 7) else 6, 48)
        is_deeply_ok([signs.get(during[-1]) for during in seen], expected[: len(seen)], 'the digits on the display')
        twice = [
            bar
            for during in seen
            for bar in LIT
            if sum((bar in one) != (bar in two) for one, two in zip(during, during[1:], strict=False)) > 1
        ]
        is_deeply_ok(twice, [], 'and no wrong one between them')

with subtest('Cells'):
    circuit = module.circuit
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the first signals in {name}')
    start = circuit.element.variants[0].cells.run(2 * TICK)
    is_ok(fastest(start, 16 * TICK), start, 'after 16 results it begins anew')

done_testing()
