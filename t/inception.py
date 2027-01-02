import os
from itertools import combinations

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit
from wirematrix.golly import find_bgolly
from wirematrix.image import to_gif
from wirematrix.library import Not
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES

EXAMPLE = curfile().dirname().sibling('example', 'device', 'inception')

cell, row, loop, junction, inverter, tiles = (
    load_module(EXAMPLE.child(f'{name}.py')) for name in ('cell', 'row', 'loop', 'junction', 'inverter', 'tiles')
)
engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
ROUND: int = cell.ROUND
ROW = {name: (number, 0) for number, name in enumerate(row.NAMES)}


def heads_in_cells(circuit: Circuit, generations: int, outside: int = ROUND) -> list[set[str]]:
    """The same as heads_inside(), but from the cells of WireWorld and not from the model."""
    shape = circuit.element.variants[0]
    grid = shape.cells
    found: list[set[str]] = [set() for _ in range(generations)]
    for time in range(generations * outside):
        for name, light in shape.lights.items():
            if grid.get(light.at) == HEAD:
                found[time // outside].add(name.partition('.')[0])
        grid = grid.run(1)
    return found


def subsets(names: list[str]) -> list[list[str]]:
    return [list(some) for size in range(1, len(names) + 1) for some in combinations(names, size)]


nobody: set[str] = set()

with subtest('example/device/inception/row.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('row.py'))], ['Row'], 'circuits')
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

with subtest('example/device/inception/loop.py'):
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

with subtest('example/device/inception/junction.py'):
    circuits = load_circuits(EXAMPLE.child('junction.py'))
    is_deeply_ok([circuit.name for circuit in circuits], ['Junction'], 'circuits')
    for heads in subsets(junction.NAMES):
        circuit = junction.junction('Watched', heads)
        wanted = cell.heads_of_wire(junction.WIRE, heads, [], 5)
        is_deeply_ok(heads_in_cells(circuit, 5), wanted, f'heads at {" ".join(heads)}')
        is_deeply_ok(cell.heads_inside(circuit, 5), wanted, 'and in the model')
    is_deeply_ok(
        [cell.heads_of_wire(junction.WIRE, [*heads], [], 3)[2] for heads in ('1', '12', '123')],
        [{'2', '3'}, {'3'}, nobody],
        'one electron goes on in two wires, two in one, and three in none',
    )

with subtest('example/device/inception/inverter.py'):
    circuits = load_circuits(EXAMPLE.child('inverter.py'))
    is_deeply_ok([circuit.name for circuit in circuits], ['Inverter'], 'circuits')
    cells = circuits[0].element.variants[0].cells
    for bits in ('10', '01', '11', '0', '1'):
        circuit = inverter.inverter('Watched', bits)
        wanted = inverter.heads_of_gate(bits, 23)
        is_deeply_ok(
            ['Y' in wanted[turn + 4] for turn in (6, 12)], [bit == '0' for bit in (bits * 2)[:2]], f'not {bits}'
        )
        is_deeply_ok(heads_in_cells(circuit, 23, tiles.ROUND), wanted, 'each cell inside')
        is_deeply_ok(cell.heads_inside(circuit, 23, tiles.ROUND, inverter.EARLY), wanted, 'and in the model')
        is_deeply_ok(circuit.element.variants[0].cells.keys(), cells.keys(), 'only the electrons differ')

    # The pattern in it is the one of the library, where both cells 10 are there.
    shape = Not.shapes[2].variant(['A'], ['Y'])
    corner = inverter.WIRE['A'][0] - shape.inputs['A'].at[0], inverter.WIRE['A'][1] - shape.inputs['A'].at[1]
    is_deeply_ok(
        {(x + corner[0], y + corner[1]) for x, y in shape.cells},
        {*inverter.WIRE.values(), inverter.TWIN},
        'the shape of Not',
    )

    # The gate alone, in step with inverter.gif: that one has a picture each 6 generations, so each generation here stays for 17 of them.
    grids = inverter.gate('10', 30)[18:]
    wanted = b''.join(to_gif([grid for grid in grids for _ in range(0, tiles.ROUND, 6)], 24))
    picture = EXAMPLE.child('not.gif')
    if os.environ.get('UPDATE'):
        picture.spew(wanted)
    ok(picture.exists and picture.slurp() == wanted, 'its animation')

    turn = 2 * inverter.CLOCK * tiles.ROUND
    for name, engine in engines.items():
        start = engine(cells, turn)
        is_ok(engine(start, turn), start, f'it repeats itself after two rounds of its clock in {name}')

done_testing()
