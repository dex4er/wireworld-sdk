from itertools import combinations

from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld import HEAD, Circuit
from wireworld.golly import find_bgolly
from wireworld.project import load_circuits, load_module
from wireworld.verify import ENGINES

EXAMPLE = curfile().dirname().sibling('example', 'inception')

cell, row, loop = (load_module(EXAMPLE.child(f'{name}.py')) for name in ('cell', 'row', 'loop'))
engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
ROUND: int = cell.ROUND
ROW = {name: (number, 0) for number, name in enumerate(row.NAMES)}


def heads_in_cells(circuit: Circuit, generations: int) -> list[set[str]]:
    """The same as heads_inside(), but from the cells of WireWorld and not from the model."""
    shape = circuit.element.variants[0]
    grid = shape.cells
    found: list[set[str]] = [set() for _ in range(generations)]
    for time in range(generations * ROUND):
        for name, light in shape.lights.items():
            if grid.get(light.at) == HEAD:
                found[time // ROUND].add(name)
        grid = grid.run(1)
    return found


def subsets(names: list[str]) -> list[list[str]]:
    return [list(some) for size in range(1, len(names) + 1) for some in combinations(names, size)]


with subtest('example/inception/row.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('row.py'))], ['Row'], 'circuits')
    nobody: set[str] = set()
    is_deeply_ok(
        cell.heads_of_wire(ROW, ['1'], [], 6),
        [{'1'}, {'2'}, {'3'}, {'4'}, {'5'}, nobody],
        'a real wire with an electron',
    )
    for heads in subsets(row.NAMES):
        circuit = row.row('Watched', heads)
        wanted = cell.heads_of_wire(ROW, heads, [], 6)
        is_deeply_ok(heads_in_cells(circuit, 6), wanted, f'heads at {" ".join(heads)}')
        is_deeply_ok(cell.heads_inside(circuit, 6), wanted, 'and in the model')

with subtest('example/inception/loop.py'):
    circuits = load_circuits(EXAMPLE.child('loop.py'))
    is_deeply_ok([circuit.name for circuit in circuits], ['Loop'], 'circuits')
    wanted = [{number} for number in '123412341']
    is_deeply_ok(cell.heads_of_wire(loop.WIRE, ['1'], ['4'], 9), wanted, 'a real loop')
    is_deeply_ok(heads_in_cells(circuits[0], 9), wanted, 'the one inside')
    is_deeply_ok(cell.heads_inside(circuits[0], 9), wanted, 'and in the model')

    # Heads with a tail on one side, on both, or without any. Only the first ones go around.
    for heads in subsets(['1', '3']):
        for tails in [[], *subsets(['2', '4'])]:
            circuit = loop.loop('Watched', heads, tails)
            wanted = cell.heads_of_wire(loop.WIRE, heads, tails, 7)
            name = f'heads at {" ".join(heads)}, tails at {" ".join(tails) or "no place"}'
            is_deeply_ok(heads_in_cells(circuit, 7), wanted, name)
            is_deeply_ok(cell.heads_inside(circuit, 7), wanted, 'and in the model')

    cells = circuits[0].element.variants[0].cells
    for name, engine in engines.items():
        start = engine(cells, 4 * ROUND)
        is_ok(engine(start, 4 * ROUND), start, f'a round is four generations inside in {name}')

done_testing()
