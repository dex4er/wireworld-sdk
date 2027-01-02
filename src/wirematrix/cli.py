"""
wirematrix - check elements and circuits, and exchange them with Golly
=====================================================================
::

    Usage: wirematrix COMMAND [OPTIONS]

      wirematrix run circuit.py
      wirematrix run --open circuit.py
      wirematrix run --open --name FullAdder circuit.py
      wirematrix check Xor
      wirematrix check circuit.py
      wirematrix info circuit.py
      wirematrix export circuit.py
      wirematrix export circuit.py --format png --generations 12
      wirematrix export circuit.py --format gif --until 200 --step 2
      wirematrix export circuit.py --colors head=yellow,tail=#b08000
      wirematrix export circuit.py --format mermaid
      wirematrix export circuit.py --format verilog-wireworld
      wirematrix export circuit.py --format verilog-model
      wirematrix stream Xor < bits.txt
      wirematrix stream circuit.py --engine bgolly < bits.txt
      wirematrix stream SerialAdder --json --bits 16 < numbers.txt
      wirematrix stream circuit.py --show --rate 1920
      wirematrix import gate.rle
      wirematrix import gate.rle --in A=1,0 --in B=1,4 --out Y=5,2 -o gate.py

    A FILE is the name of an element of the library, as Xor, or a .py script with classes
    of elements and with circuits in its variables, or in lists there.

    wirematrix run [OPTIONS] SCRIPT [ARGUMENTS]
    Run a .py script, and compile the circuits in its variables: it shows whether the
    elements and the wires fit and the signals meet. Use check to compare them with
    WireWorld. Options after the script are its own ones.

    Options:
          --name <name>   Only the circuit of this name
          --open   Write the circuits into build, as .rle, and open them in Golly, which
                   shows the last one, so choose it with --name

    wirematrix check FILE...
    Run elements against their logic(), and circuits against their simulation.

    Options:
          --engine <name>   Only this engine, wireworld or bgolly, can be repeated

    wirematrix info FILE...
    Tell how large elements and circuits are, how many bits they remember, for what distance of
    signals they are made, how often their clocks tick, how long it takes until the answer is
    there, and of how many elements and wires they are. Nothing is checked, and no cells run.

    Options:
          --json   The numbers as JSON, a line for each circuit and for each shape of an
                   element
          --yaml   The same as YAML, a document for each one

    wirematrix export FILE...
    Write elements and circuits as patterns, pictures or diagrams.

    Options:
          --colors <list>   Colors of the cells in rle, png and gif, as head=white,tail=#0080ff,
                            for empty, head, tail, wire and line, which is between the cells
                            of a picture. The environment variable WIREMATRIX_COLORS has the
                            ones for every time, in the window of Golly too
          --format <name>   Format of the files: rle or mc for Golly, png for a picture,
                            gif for an animation, text for the diagram alone, as .txt,
                            mermaid for a flowchart of the elements and of what is
                            connected to what, as .mmd, verilog-wireworld for a chip
                            with the cells as its parts and with an output for each
                            lamp, as .wireworld.v, verilog-model for one with gates
                            and flip-flops in place of the cells, as .model.v,
                            defaults to rle
      -g, --generations <number>   Run the pattern first, defaults to 0
          --leads <number>   Cells of wire added to each port, defaults to 4 for
                             circuits and to 0 for elements
      -o, --output <dir>   Directory for the files, defaults to build
          --orientations   All rotations and flips
          --scale <number>   Pixels of a cell, defaults to 12 for png and to 4 for gif, with
                             lines between cells from 6 on
          --step <number>   Generations from one picture of a gif to the next one, defaults
                            to 1
          --until <number>   The last generation of a gif, defaults to the one when a signal
                             has got through

    wirematrix stream FILE
    Read signals from the standard input, a line for each period, and write what comes out
    of the circuit, a line for each line. A line has a digit for each input, 0 or 1, in
    the order that is shown at the start, as 01 or 0 1. With --json it is an object with
    numbers, as {"A": 7, "B": 5}, and inputs without signals can be left out.

    Options:
          --bits <number>   With --json, a number comes to an input as so many bits, one after
                            another from the lowest one, and a line takes as many periods
          --engine <name>   What runs the circuit: model, the simulation without cells, or
                            the cells in wireworld or bgolly, or in the window of
                            golly, to watch them, defaults to model. There + and -
                            change the speed, and space makes a pause
          --json   Lines of JSON, where A0, A1 and so on are the bits of a number A
          --name <name>   The circuit or the element of this name, when there are more
          --period <number>   Generations between lines, defaults to the shortest one
          --rate <number>   Not faster than so many generations in a second
          --show   Write what the lamps and the displays show to the standard error, each
                   time that it changes, with the generation. Only the model knows it. A
                   circuit without inputs runs by itself then, until Ctrl+C. With --json
                   these are lines of JSON too
          --speed <number>   With --engine golly, the speed at the start, from 1 to 10,
                             defaults to 5
          --until <number>   With --show and without inputs, the last generation
          --wait   Take the next line only when the answer to the one before is there

    wirematrix import PATTERN
    Make a class of an element of a pattern, .rle or any other format that Golly opens.
    Without --out it only prints the pattern, to find the coordinates of its ports.

    Options:
          --crop <x0,y0,x1,y1>   Take only this part, inclusive
          --delay <number>   Do not measure, for elements with a state
          --in <name=x,y>   Input port, can be repeated; name=x,y,N gives the side of its
                            wire, N, E, S or W
          --keep-electrons   Keep heads and tails, which are made conductors otherwise
          --name <name>   Name of the class, defaults to the name of the file
      -o, --output <file>   File for the class, a .py, printed without it
          --out <name=x,y>   Output port, as --in
          --period <range>   Generations between signals, as 5+ or 4-6, or 4 for a clock
                             inside, measured without it

    Options:
      -h, --help   Show this summary
"""

from __future__ import annotations

import os
import re
import sys
import time
import traceback
from collections.abc import Callable, Iterable, Iterator
from dataclasses import asdict, replace
from functools import partial
from itertools import repeat
from typing import cast

from Pyjo.File import path
from Pyjo.GetOpt import GetOpt, format_usage
from Pyjo.JSON import from_json, to_json
from Pyjo.Util import extract_usage
from Pyjo.YAML import dump

from .circuit import Circuit, CircuitError, choose
from .element import (
    Period,
    Shape,
    Variant,
    write_class,
)
from .entity import Entity, Shows
from .golly import find_bgolly, open_golly, read_pattern
from .grid import CONDUCTOR, EMPTY, NEIGHBOURS, CollisionError, Grid, Point
from .info import measure, write_info
from .project import load_subjects, run_script
from .render import FORMATS, render_entity, write_shape
from .simulation import SimulationError
from .stream import STREAM_ENGINES, Stream, alone
from .verify import ENGINES, Inputs, Outputs, VerifyError, check_entity, probe
from .view import write_shows
from .wire import RouteError
from .words import Words


class UsageError(Exception):
    pass


def parse(getopt: GetOpt, argv: list[str], most: int | None = None):
    """The options of a command and its arguments, at least one and up to most of them."""
    opts = getopt.parse(argv)
    if not opts or not argv or (most and len(argv) > most):
        raise UsageError
    return opts, argv


def run(argv: list[str]) -> int:
    opts, (script, *args) = parse(GetOpt(require_order=True).option('name=s').option('open'), argv)
    try:
        circuits = run_script(script, args)
        if opts.name is not None:
            circuits = choose(circuits, [opts.name])
        for circuit in circuits:
            shape = circuit.element.variants[0]
            delays = ', '.join(f'{name} after {delay}' for name, delay in shape.delay.items())
            delays = f', {delays} generations' if delays else ''
            loop = f', the longest loop takes {circuit.loop}' if circuit.loop else ''
            print(f'ok    {circuit.name}: {shape.width}x{shape.height} cells{delays}{loop}')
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
        if len(files) > 1:
            print(f'note: Golly shows only {circuits[-1].name}, choose another one with --name', file=sys.stderr)
        open_golly(files)
    return 0


# An element or a circuit to look at: its name, a function that gives it, and the variant.
type Case = tuple[str, Callable[[], Entity | Circuit], int]


def load_cases(file: str) -> list[Case]:
    """The circuits of a file, and each shape of its elements."""
    cases: list[Case] = []
    for subject in load_subjects(file):
        if isinstance(subject, Circuit):
            cases.append((subject.name, lambda circuit=subject: circuit, 0))
            continue
        element = Entity(subject).element
        for number in range(len(element.variants)):
            cases.append((f'{element.name} variant {number}', partial(Entity, subject), number))
    return cases


def info(argv: list[str]) -> int:
    opts, files = parse(GetOpt().option('json').option('yaml'), argv)
    if opts.json and opts.yaml:
        raise ValueError('either --json or --yaml, not both')
    failures = 0
    for file in files:
        for name, make, number in load_cases(file):
            try:
                found = measure(make(), number)
            except (CircuitError, CollisionError, RouteError, SimulationError) as error:
                failures += 1
                # Only the numbers are on the standard output then.
                print(f'FAIL  {name}: {error}', file=sys.stderr if opts.json or opts.yaml else sys.stdout)
                continue
            if opts.json:
                print(to_json(asdict(found)), flush=True)
            elif opts.yaml:
                print(dump(asdict(found), explicit_start=True), end='', flush=True)
            else:
                print(write_info(found), flush=True)
    return 1 if failures else 0


def check(argv: list[str]) -> int:
    opts, files = parse(GetOpt().option('engine=s@', choices=list(ENGINES)), argv)
    engines = opts.engine or [e for e in ENGINES if e != 'bgolly' or find_bgolly()]
    if 'bgolly' not in engines:
        print('note: checked without bgolly', file=sys.stderr)
    failures = 0
    for file in files:
        for name, make, number in load_cases(file):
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
    getopt.option('colors=s', default='')
    getopt.option('format=s', choices=list(FORMATS), default='rle')
    getopt.option('g|generations=i', default=0)
    getopt.option('leads=i')
    getopt.option('o|output=s', default='build')
    getopt.option('orientations')
    getopt.option('scale=i')
    getopt.option('step=i', default=1)
    getopt.option('until=i')
    opts, files = parse(getopt, argv)
    if opts.generations < 0 or (opts.leads or 0) < 0:
        raise UsageError
    if opts.colors and opts.format not in ('rle', 'png', 'gif'):
        raise ValueError(f'{opts.format} has no colors, only rle, png and gif have them')
    schemes = {'mermaid': 'a flowchart', 'verilog-model': 'a model'}
    if opts.format in schemes:
        what = schemes[opts.format]
        if opts.generations or opts.until is not None or opts.step != 1 or opts.scale or opts.leads is not None:
            raise ValueError(f'{what} has no cells, so neither generations nor a scale nor wires on its ports')
        if opts.orientations:
            raise ValueError(f'{what} has no orientations')
    if opts.format == 'verilog-wireworld' and (opts.orientations or opts.leads is not None):
        raise ValueError('a chip has pins, so neither orientations nor wires on its ports')
    output = path(opts.output).make_path()
    if opts.format in schemes:
        for file in files:
            for subject in load_subjects(file):
                entity = subject if isinstance(subject, Circuit) else Entity(subject)
                name = entity.name if isinstance(entity, Circuit) else entity.element.name
                print(render_entity(entity, output.child(f'{name}.{FORMATS[opts.format]}')))
        return 0
    for file in files:
        # The shapes to write, with the inputs that have a signal and the cells of wire on the ports.
        subjects: list[tuple[str, Variant, list[str], int]] = []
        for subject in load_subjects(file):
            if isinstance(subject, Circuit):
                signals = [name for name, on in subject.input.items() if on]
                subjects.append((subject.name, subject.element.variants[0], signals, 4))
                continue
            element = Entity(subject).element
            for number, variant in enumerate(element.variants):
                suffix = f'-{number}' if len(element.variants) > 1 else ''
                subjects.append((element.name + suffix, variant, [], 0))
        for name, variant, signals, leads in subjects:
            shapes = [(name, variant)]
            if opts.orientations:
                shapes = [(f'{name}-{turn}', shape) for turn, shape in variant.orientations()]
            for stem, shape in shapes:
                target = output.child(f'{stem}.{FORMATS[opts.format]}')
                if opts.leads is not None:
                    leads = opts.leads
                print(
                    write_shape(
                        target,
                        name,
                        shape,
                        signals,
                        leads,
                        opts.generations,
                        opts.until,
                        opts.step,
                        opts.scale,
                        opts.colors,
                    )
                )
    return 0


def cut_variant(cells: Grid, inputs: dict[str, str], outputs: dict[str, str]) -> Variant:
    """Turn bare cells into a shape: ports by coordinates, "+" around the wires."""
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

    def char(x: int, y: int) -> str:
        state = cells.get((x, y), EMPTY)
        if state != EMPTY:
            return '.@*#'[state]
        return '+' if any((x + dx, y + dy) in cells for dx, dy in NEIGHBOURS) else '.'

    diagram = '\n'.join(''.join(char(x, y) for x in range(width)) for y in range(height))
    shape = Shape(
        diagram,
        delay=0,
        at={name: (x + left, y + top) for name, ((x, y), _) in specs.items()},
        facing={name: side for name, (_, side) in specs.items()},
    )
    return shape.variant(list(inputs), list(outputs))


def write_logic(table: list[tuple[Inputs, Outputs]]) -> list[str]:
    """The lines of logic() for a table of truth."""
    lines: list[str] = []
    names = list(table[0][0])
    for output in table[0][1]:
        rows = [tuple(given.values()) for given, out in table if out[output]]
        inputs = ', '.join(f'self.{name}' for name in names)
        # Without a signal there is nothing on the output, so one input has nothing else to say.
        lines.append(f'self.{output} = ' + (inputs if len(names) == 1 else f'({inputs}) in {rows}'))
    return lines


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
        variant = replace(variant, delay=delay, period=opts.period, clocked=bool(opts.period and opts.period.exact))
        logic = ["raise NotImplementedError('what it does with its inputs')"]
    else:
        found = probe(variant)
        period = opts.period or Period(found.period)
        variant = replace(variant, delay=found.delay, period=period, clocked=period.exact)
        logic = write_logic(found.table)
        for signals in found.table:
            print('  ->  '.join(' '.join(f'{n}={v:d}' for n, v in s.items()) for s in signals))
    # As gate-XOR.mcl, whose class is GateXOR.
    words = re.split(r'\W+', source.basename(f'.{source.extname}'))
    name = opts.name or ''.join(word[:1].upper() + word[1:] for word in words)
    text = write_class(name, variant, logic)
    if opts.output:
        with opts.output.open('x') as file:
            file.write(text)
        print(opts.output)
    else:
        print(text, end='')
    return 0


def read_slots(lines: Iterable[str], names: list[str]) -> Iterator[Inputs]:
    """The signals of each line, in the order of names."""
    for number, line in enumerate(lines, 1):
        bits = ''.join(line.split())
        if len(bits) != len(names) or set(bits) - set('01'):
            wanted = (
                f'a digit 0 or 1 for each of {", ".join(names)}' if names else 'an empty line, as there are no inputs'
            )
            raise ValueError(f'line {number}: {line.strip()!r} is not {wanted}')
        yield {name: bit == '1' for name, bit in zip(names, bits, strict=True)}


def read_words(lines: Iterable[str], words: Words) -> Iterator[Inputs]:
    """The slots of each line, an object of JSON with numbers."""
    for number, line in enumerate(lines, 1):
        try:
            # Without inputs there is nothing to say.
            values: object = from_json(line) if line.strip() or words.inputs else {}
            if not isinstance(values, dict):
                raise ValueError(f'{line.strip()} is not an object, as {{"{next(iter(words.inputs), "A")}": 1}}')
            yield from words.split(cast('dict[str, object]', values))
        except ValueError as error:
            raise ValueError(f'line {number}: {error}') from None


def paced(slots: Iterable[Inputs], seconds: float) -> Iterator[Inputs]:
    """The same slots, each one not before its time."""
    start = time.monotonic()
    for number, slot in enumerate(slots):
        time.sleep(max(0, start + number * seconds - time.monotonic()))
        yield slot


def stream(argv: list[str]) -> int:
    getopt = GetOpt()
    getopt.option('bits=i')
    getopt.option('engine=s', choices=list(STREAM_ENGINES), default='model')
    getopt.option('json')
    getopt.option('name=s')
    getopt.option('period=i')
    getopt.option('rate=i')
    getopt.option('show')
    getopt.option('speed=i')
    getopt.option('until=i')
    getopt.option('wait')
    opts, (file,) = parse(getopt, argv, most=1)
    if opts.bits is not None and not opts.json:
        raise ValueError('--bits is for numbers, which need --json')
    if opts.rate is not None and opts.rate < 1:
        raise ValueError(f'--rate is at least 1 generation in a second, not {opts.rate}')
    if opts.rate is not None and opts.engine == 'golly':
        raise ValueError('the window of Golly has --speed and its keys in place of --rate')
    subjects = {s.name if isinstance(s, Circuit) else Entity(s).element.name: s for s in load_subjects(file)}
    if opts.name is not None:
        if opts.name not in subjects:
            raise ValueError(f'{file}: no {opts.name}, there is {", ".join(subjects)}')
        subject = subjects[opts.name]
    else:
        # The elements of a script are there for its circuits.
        found = [s for s in subjects.values() if isinstance(s, Circuit)] or list(subjects.values())
        if len(found) > 1:
            raise ValueError(f'{file}: choose one with --name: {", ".join(subjects)}')
        subject = found[0]
    circuit = subject if isinstance(subject, Circuit) else alone(subject, opts.period)
    variant = circuit.element.variants[0]
    inputs, outputs = list(variant.inputs), list(variant.outputs)
    words = Words(inputs, outputs, opts.bits)

    def watch(at: int, shows: dict[str, Shows]) -> None:
        text = to_json({'time': at, 'shows': shows}) if opts.json else write_shows(at, shows)
        print(text, file=sys.stderr, flush=True)

    flow = Stream(circuit, opts.period, opts.engine, opts.wait, words.slots, opts.speed, watch if opts.show else None)
    by_itself = opts.show and not inputs
    if opts.until is not None and not by_itself:
        raise ValueError('--until is for --show and a circuit without inputs, as the lines tell the end otherwise')
    if opts.json:
        given, result = words.describe(words.inputs) or 'an empty line', words.describe(words.outputs)
        slots = read_words(sys.stdin, words)
    else:
        given, result = ' '.join(inputs) or 'an empty line', ' '.join(outputs)
        slots = read_slots(sys.stdin, inputs)
    if by_itself:
        nothing: Inputs = {}
        slots = repeat(nothing)
        if opts.until is not None:
            # The answer to the last slot is there in time as well.
            slots = repeat(nothing, max(1, (opts.until - flow.start - flow.latest) // flow.step + 1))
        given, result = f'{circuit.name} by itself', result or 'no outputs'
    if opts.rate:
        slots = paced(slots, flow.step / words.slots / opts.rate)
    behind = -(-flow.behind // words.slots)
    late = f', {behind} line{"s" if behind > 1 else ""} later' if behind else ''
    print(f'note: {given} -> {result}{late}, a line is {flow.step} generations', file=sys.stderr)
    try:
        answers: list[Outputs] = []
        for answer in flow.answers(slots):
            answers.append(answer)
            if len(answers) < words.slots or not outputs:
                continue
            print(
                to_json(words.join(answers)) if opts.json else ' '.join(f'{answer[n]:d}' for n in outputs), flush=True
            )
            answers.clear()
    except BrokenPipeError:
        # The next program of the pipe, as head, has enough. Python would complain once more at its end.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    return 0


COMMANDS = {'run': run, 'check': check, 'info': info, 'export': export, 'stream': stream, 'import': import_}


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
        print(f'wirematrix: {error}', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
