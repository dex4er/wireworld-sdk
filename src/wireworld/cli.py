"""
wireworld - check elements and circuits, and exchange them with Golly
=====================================================================
::

    Usage: wireworld COMMAND [OPTIONS]

      wireworld run circuit.py
      wireworld run --open circuit.py
      wireworld check Xor
      wireworld check circuit.py
      wireworld export circuit.py --format mc
      wireworld export circuit.py --format png --generations 12
      wireworld import gate.rle
      wireworld import gate.rle --in A=1,0 --in B=1,4 --out Y=5,2 -o gate.yaml

    A FILE is a definition of an element, a .yaml, the name of an element of the
    library, as Xor, or a .py script with circuits in its variables.

    wireworld run [OPTIONS] SCRIPT [ARGUMENTS]
    Run a .py script, and compile the circuits in its variables: it shows whether the
    elements and the wires fit and the signals meet. Use check to compare them with
    WireWorld. Options after the script are its own ones.

    Options:
          --open   Write the circuits into build, as .rle, and open them in Golly

    wireworld check FILE...
    Run elements against their logic(), and circuits against their simulation.

    Options:
          --engine <name>   Only this engine, python or bgolly, can be repeated

    wireworld export FILE...
    Write elements and circuits as patterns, definitions or pictures.

    Options:
          --format <name>   Format of the files: rle or mc for Golly, yaml for a definition
                            of an element, png for a picture, defaults to rle
      -g, --generations <number>   Run the pattern first, defaults to 0
          --leads <number>   Cells of wire added to each port, defaults to 4 for
                             circuits and to 0 for elements
      -o, --output <dir>   Directory for the files, defaults to build
          --orientations   All rotations and flips

    wireworld import PATTERN
    Make a definition of a pattern, .rle or any other format that Golly opens. Without
    --out it only prints the pattern, to find the coordinates of its ports.

    Options:
          --crop <x0,y0,x1,y1>   Take only this part, inclusive
          --delay <number>   Do not measure, for elements with a state
          --in <name=x,y>   Input port, can be repeated; name=x,y,N gives the side of its
                            wire, N, E, S or W
          --keep-electrons   Keep heads and tails, which are made conductors otherwise
          --name <name>   Name of the element, defaults to the name of the file
      -o, --output <file>   File for the definition, printed without it
          --out <name=x,y>   Output port, as --in
          --period <range>   Generations between signals, as 5+ or 4-6, or 4 for a clock
                             inside, measured without it

    Options:
      -h, --help   Show this summary
"""

from __future__ import annotations

import sys
import traceback
from collections.abc import Callable
from dataclasses import replace
from functools import partial

from Pyjo.File import File, path
from Pyjo.GetOpt import GetOpt, format_usage
from Pyjo.Util import extract_usage

from .circuit import Circuit, CircuitError
from .element import (
    Element,
    Period,
    Variant,
    dump_element,
    load_element,
    parse_variant,
)
from .entity import Entity
from .golly import find_bgolly, open_golly, read_pattern
from .grid import CONDUCTOR, EMPTY, NEIGHBOURS, CollisionError, Grid, Point
from .project import find_file, load_circuits, load_class, run_script
from .render import FORMATS, render_entity, write_shape
from .simulation import SimulationError
from .verify import ENGINES, VerifyError, check_entity, probe
from .wire import RouteError


class UsageError(Exception):
    pass


def parse(getopt: GetOpt, argv: list[str], most: int | None = None):
    """The options of a command and its arguments, at least one and up to most of them."""
    opts = getopt.parse(argv)
    if not opts or not argv or (most and len(argv) > most):
        raise UsageError
    return opts, argv


def run(argv: list[str]) -> int:
    opts, (script, *args) = parse(GetOpt(require_order=True).option('open'), argv)
    try:
        circuits = run_script(script, args)
        for circuit in circuits:
            shape = circuit.element.variants[0]
            delays = ', '.join(f'{name} after {delay}' for name, delay in shape.delay.items())
            print(f'ok    {circuit.name}: {shape.width}x{shape.height} cells, {delays} generations')
    except (CircuitError, CollisionError, RouteError, SimulationError) as error:
        print(f'FAIL  {script}: {error}')
        return 1
    except Exception:
        # A mistake in the script, whose place matters.
        traceback.print_exc()
        return 1
    if opts.open:
        if not circuits:
            raise ValueError(f'{script}: no variable is a Circuit, there is nothing to open')
        output = path('build').make_path()
        files = [render_entity(circuit, output.child(f'{circuit.name}.rle')) for circuit in circuits]
        print(*files, sep='\n')
        open_golly(files)
    return 0


def load_circuit(file: File, number: int) -> Circuit:
    return load_circuits(file)[number]


def check(argv: list[str]) -> int:
    opts, files = parse(GetOpt().option('engine=s@', choices=list(ENGINES)), argv)
    engines = opts.engine or [e for e in ENGINES if e != 'bgolly' or find_bgolly()]
    if 'bgolly' not in engines:
        print('note: checked without bgolly', file=sys.stderr)
    failures = 0
    for file in map(find_file, files):
        # What to check: its name, a function that makes it anew, and the variant.
        subjects: list[tuple[str, Callable[[], Entity | Circuit], int]] = []
        if file.extname == 'py':
            for number, circuit in enumerate(load_circuits(file)):
                make = partial(load_circuit, file, number)
                subjects.append((circuit.name, make, 0))
        else:
            element = load_element(file)
            make = partial(Entity, load_class(file, element.name), element)
            for number in range(len(element.variants)):
                subjects.append((f'{element.name} variant {number}', make, number))
        for name, make, number in subjects:
            for engine in engines:
                try:
                    check_entity(make, number, ENGINES[engine])
                    print(f'ok    {name} ({engine})')
                except (VerifyError, CircuitError, SimulationError) as error:
                    failures += 1
                    print(f'FAIL  {name} ({engine}): {error}')
    return 1 if failures else 0


def export(argv: list[str]) -> int:
    getopt = GetOpt()
    getopt.option('format=s', choices=list(FORMATS), default='rle')
    getopt.option('g|generations=i', default=0)
    getopt.option('leads=i')
    getopt.option('o|output=s', default='build')
    getopt.option('orientations')
    opts, files = parse(getopt, argv)
    if opts.generations < 0 or (opts.leads or 0) < 0:
        raise UsageError
    output = path(opts.output).make_path()
    for file in map(find_file, files):
        # The shapes to write, with the inputs that have a signal.
        subjects: list[tuple[str, Variant, list[str]]] = []
        if file.extname == 'py':
            leads = 4
            for circuit in load_circuits(file):
                signals = [name for name, on in circuit.input.items() if on]
                subjects.append((circuit.name, circuit.element.variants[0], signals))
        else:
            leads = 0
            element = load_element(file)
            for number, variant in enumerate(element.variants):
                suffix = f'-{number}' if len(element.variants) > 1 else ''
                subjects.append((element.name + suffix, variant, []))
        for name, variant, signals in subjects:
            shapes = [(name, variant)]
            if opts.orientations:
                shapes = [(f'{name}-{turn}', shape) for turn, shape in variant.orientations()]
            for stem, shape in shapes:
                target = output.child(f'{stem}.{opts.format}')
                if opts.leads is not None:
                    leads = opts.leads
                print(write_shape(target, name, shape, signals, leads, opts.generations))
    return 0


def cut_variant(cells: Grid, inputs: dict[str, str], outputs: dict[str, str]) -> Variant:
    """Turn bare cells into a definition: ports by coordinates, "+" around the wires."""
    cells = cells.normalized()
    _, _, x1, y1 = cells.bounds()
    specs: dict[str, tuple[Point, str]] = {}
    for name, value in (inputs | outputs).items():
        x, y, *facing = value.split(',')
        at = (int(x), int(y))
        edges = {'N': at[1] == 0, 'E': at[0] == x1, 'S': at[1] == y1, 'W': at[0] == 0}
        sides = facing or [side for side, touches in edges.items() if touches]
        if len(sides) != 1:
            raise ValueError(f'port {name}: add the side of its wire, as {name}={value},N')
        specs[name] = (at, sides[0])
    # A margin of reserved cells, but not on the sides where the ports have to stay on the edge.
    taken = {side for _, side in specs.values()}
    left, top = 'W' not in taken, 'N' not in taken
    width, height = x1 + 1 + left + ('E' not in taken), y1 + 1 + top + ('S' not in taken)
    cells = cells.map(lambda p: (p[0] + left, p[1] + top))
    letters = {(x + left, y + top): n for n, ((x, y), _) in specs.items() if len(n) == 1}

    def char(x: int, y: int) -> str:
        state = cells.get((x, y), EMPTY)
        if state == CONDUCTOR:
            return letters.get((x, y), '#')
        if state != EMPTY:
            return '.@*'[state]
        return '+' if any((x + dx, y + dy) in cells for dx, dy in NEIGHBOURS) else '.'

    def ports(names: dict[str, str]) -> dict[str, dict[str, object]]:
        return {n: {'at': [specs[n][0][0] + left, specs[n][0][1] + top], 'facing': specs[n][1]} for n in names}

    diagram = '\n'.join(''.join(char(x, y) for x in range(width)) for y in range(height))
    return parse_variant(
        {
            'diagram': diagram,
            'ports': {'in': ports(inputs), 'out': ports(outputs)},
            'delay': dict.fromkeys(outputs, 0),
        }
    )


def import_(argv: list[str]) -> int:
    inputs: dict[str, str] = {}
    outputs: dict[str, str] = {}
    getopt = GetOpt()
    getopt.option('crop=s')
    getopt.option('delay=i')
    getopt.option('in=s%', inputs)
    getopt.option('keep-electrons')
    getopt.option('name=s')
    getopt.option('o|output=s', type=path)
    getopt.option('out=s%', outputs)
    getopt.option('period=s', type=Period.parse)
    opts, files = parse(getopt, argv, most=1)
    source = path(files[0])

    cells = read_pattern(source).normalized()
    if opts.crop:
        x0, y0, x1, y1 = map(int, opts.crop.split(','))
        cells = Grid({(x, y): s for (x, y), s in cells.items() if x0 <= x <= x1 and y0 <= y <= y1})
        cells = cells.normalized()
    if not cells:
        raise ValueError('nothing to import: no cells there')
    if not opts.keep_electrons:
        cells = Grid(dict.fromkeys(cells, CONDUCTOR))
    if not outputs:
        _, _, x1, y1 = cells.bounds()
        print(cells)
        print(f'\n{x1 + 1}x{y1 + 1} cells, 0,0 is the top left one. Name the ports with --in, --out.')
        return 0
    variant = cut_variant(cells, inputs, outputs)
    if opts.delay is not None:
        delay = dict.fromkeys(outputs, opts.delay)
        variant = replace(variant, delay=delay, period=opts.period)
    else:
        found = probe(variant)
        variant = replace(variant, delay=found.delay, period=opts.period or Period(found.period))
        for signals in found.table:
            print('  ->  '.join(' '.join(f'{n}={v:d}' for n, v in s.items()) for s in signals))
    name = opts.name or source.basename(f'.{source.extname}')
    text = dump_element(Element(name, [variant]))
    if opts.output:
        with opts.output.open('x') as file:
            file.write(text)
        print(opts.output)
    else:
        print(text, end='')
    return 0


COMMANDS = {'run': run, 'check': check, 'export': export, 'import': import_}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # What comes after a script are arguments of its own.
    if {'-h', '--help'} & set(argv[:2] if argv[:1] == ['run'] else argv):
        print(format_usage(extract_usage(__file__)), end='')
        return 0
    try:
        if not argv or argv[0] not in COMMANDS:
            raise UsageError
        return COMMANDS[argv[0]](argv[1:])
    except UsageError:
        print(format_usage(extract_usage(__file__)), end='', file=sys.stderr)
        return 2
    except (ValueError, OSError, RuntimeError, AssertionError) as error:
        print(f'wireworld: {error}', file=sys.stderr)
        return 1
