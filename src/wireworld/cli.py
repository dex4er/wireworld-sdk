"""
wireworld - check the library, and exchange its elements with Golly
===================================================================
::

    Usage: wireworld COMMAND [OPTIONS]

      wireworld check xor.yaml
      wireworld export xor.yaml --format mc
      wireworld import gate.rle
      wireworld import gate.rle --in A=1,0 --in B=1,4 --out Y=5,2 -o gate.yaml

    wireworld check ELEMENT.yaml...
    Run elements against their logic().

    Options:
          --engine <name>   Only this engine, python or bgolly, can be repeated

    wireworld export ELEMENT.yaml...
    Write elements as patterns for Golly.

    Options:
          --format <name>   Format of the files, rle or mc, defaults to rle
      -o, --output <dir>   Directory for the files, defaults to build/golly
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
          --period <number>   Period of the signals, measured without it

    Options:
      -h, --help   Show this summary
"""

from __future__ import annotations

import sys
from dataclasses import replace

from Pyjo.File import path
from Pyjo.GetOpt import GetOpt, format_usage
from Pyjo.Util import extract_usage

from .element import (
    Element,
    Variant,
    dump_element,
    load_element,
    parse_variant,
)
from .entity import Entity, load_class
from .golly import find_bgolly, read_pattern, write_pattern
from .grid import CONDUCTOR, EMPTY, NEIGHBOURS, Grid
from .verify import ENGINES, VerifyError, check_entity, probe


class UsageError(Exception):
    pass


def parse(getopt: GetOpt, argv: list[str], most: int | None = None):
    """The options of a command and its arguments, at least one and up to most of them."""
    opts = getopt.parse(argv)
    if not opts or not argv or (most and len(argv) > most):
        raise UsageError
    return opts, argv


def check(argv: list[str]) -> int:
    opts, files = parse(GetOpt().option("engine=s@", choices=list(ENGINES)), argv)
    engines = opts.engine or [e for e in ENGINES if e != "bgolly" or find_bgolly()]
    if "bgolly" not in engines:
        print("note: checked without bgolly", file=sys.stderr)
    failures = 0
    for file in files:
        element = load_element(file)
        cls = load_class(file, element.name)
        for number in range(len(element.variants)):
            for engine in engines:
                label = f"{element.name} variant {number} ({engine})"
                try:
                    check_entity(lambda: Entity(cls, element), number, ENGINES[engine])
                    print(f"ok    {label}")
                except VerifyError as error:
                    failures += 1
                    print(f"FAIL  {label}: {error}")
    return 1 if failures else 0


def export(argv: list[str]) -> int:
    getopt = GetOpt()
    getopt.option("format=s", choices=["rle", "mc"], default="rle")
    getopt.option("o|output=s", default="build/golly")
    getopt.option("orientations")
    opts, files = parse(getopt, argv)
    output = path(opts.output).make_path()
    for file in files:
        element = load_element(file)
        for number, variant in enumerate(element.variants):
            shapes = variant.orientations() if opts.orientations else [("r0", variant)]
            for orientation, shape in shapes:
                stem = element.name
                if len(element.variants) > 1:
                    stem += f"-{number}"
                if opts.orientations:
                    stem += f"-{orientation}"
                target = output.child(f"{stem}.{opts.format}")
                ports = ", ".join(f"{p.name} {p.at[0]},{p.at[1]}" for p in shape.ports.values())
                write_pattern(target, shape.cells, [stem, f"ports: {ports}"])
                print(target)
    return 0


def cut_variant(cells: Grid, inputs: dict[str, str], outputs: dict[str, str]) -> Variant:
    """Turn bare cells into a definition: ports by coordinates, "+" around the wires."""
    cells = cells.normalized()
    _, _, x1, y1 = cells.bounds()
    specs = {}
    for name, value in (inputs | outputs).items():
        x, y, *facing = value.split(",")
        at = (int(x), int(y))
        edges = {"N": at[1] == 0, "E": at[0] == x1, "S": at[1] == y1, "W": at[0] == 0}
        sides = facing or [side for side, touches in edges.items() if touches]
        if len(sides) != 1:
            raise ValueError(f"port {name}: add the side of its wire, as {name}={value},N")
        specs[name] = (at, sides[0])
    # A margin of reserved cells, but not on the sides where the ports have to stay on the edge.
    taken = {side for at, side in specs.values()}
    left, top = "W" not in taken, "N" not in taken
    width, height = x1 + 1 + left + ("E" not in taken), y1 + 1 + top + ("S" not in taken)
    cells = cells.map(lambda p: (p[0] + left, p[1] + top))
    letters = {(x + left, y + top): n for n, ((x, y), _) in specs.items() if len(n) == 1}

    def char(x: int, y: int) -> str:
        state = cells.get((x, y), EMPTY)
        if state == CONDUCTOR:
            return letters.get((x, y), "#")
        if state != EMPTY:
            return ".@*"[state]
        return "+" if any((x + dx, y + dy) in cells for dx, dy in NEIGHBOURS) else "."

    def ports(names: dict[str, str]) -> dict[str, dict[str, object]]:
        return {
            n: {"at": [specs[n][0][0] + left, specs[n][0][1] + top], "facing": specs[n][1]}
            for n in names
        }

    diagram = "\n".join("".join(char(x, y) for x in range(width)) for y in range(height))
    return parse_variant(
        {
            "diagram": diagram,
            "ports": {"in": ports(inputs), "out": ports(outputs)},
            "delay": dict.fromkeys(outputs, 0),
        }
    )


def import_(argv: list[str]) -> int:
    inputs: dict[str, str] = {}
    outputs: dict[str, str] = {}
    getopt = GetOpt()
    getopt.option("crop=s")
    getopt.option("delay=i")
    getopt.option("in=s%", inputs)
    getopt.option("keep-electrons")
    getopt.option("name=s")
    getopt.option("o|output=s", type=path)
    getopt.option("out=s%", outputs)
    getopt.option("period=i")
    opts, files = parse(getopt, argv, most=1)
    source = path(files[0])

    cells = read_pattern(source).normalized()
    if opts.crop:
        x0, y0, x1, y1 = map(int, opts.crop.split(","))
        cells = Grid({(x, y): s for (x, y), s in cells.items() if x0 <= x <= x1 and y0 <= y <= y1})
        cells = cells.normalized()
    if not cells:
        raise ValueError("nothing to import: no cells there")
    if not opts.keep_electrons:
        cells = Grid(dict.fromkeys(cells, CONDUCTOR))
    if not outputs:
        _, _, x1, y1 = cells.bounds()
        print(cells)
        print(f"\n{x1 + 1}x{y1 + 1} cells, 0,0 is the top left one. Name the ports with --in, --out.")
        return 0
    variant = cut_variant(cells, inputs, outputs)
    if opts.delay is not None:
        delay = dict.fromkeys(outputs, opts.delay)
        variant = replace(variant, delay=delay, period=opts.period)
    else:
        found = probe(variant)
        variant = replace(variant, delay=found.delay, period=opts.period or found.period)
        for signals in found.table:
            print("  ->  ".join(" ".join(f"{n}={v:d}" for n, v in s.items()) for s in signals))
    name = opts.name or source.basename(f".{source.extname}")
    text = dump_element(Element(name, [variant]))
    if opts.output:
        with opts.output.open("x") as file:
            file.write(text)
        print(opts.output)
    else:
        print(text, end="")
    return 0


COMMANDS = {"check": check, "export": export, "import": import_}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if {"-h", "--help"} & set(argv):
        print(format_usage(extract_usage(__file__)), end="")
        return 0
    try:
        if not argv or argv[0] not in COMMANDS:
            raise UsageError
        return COMMANDS[argv[0]](argv[1:])
    except UsageError:
        print(format_usage(extract_usage(__file__)), end="", file=sys.stderr)
        return 2
    except (ValueError, OSError, RuntimeError, AssertionError) as error:
        print(f"wireworld: {error}", file=sys.stderr)
        return 1
