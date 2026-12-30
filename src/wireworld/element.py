"""Definitions of elements: ASCII art diagrams with ports and timing, stored as YAML."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from typing import Any, cast

import Pyjo.Exception
from Pyjo.File import File, path
from Pyjo.YAML import dump, load

from .grid import CONDUCTOR, HEAD, TAIL, Grid, Point

DIRECTIONS: dict[str, Point] = {'N': (0, -1), 'E': (1, 0), 'S': (0, 1), 'W': (-1, 0)}

ORIENTATIONS: dict[str, Callable[[Point], Point]] = {
    'r0': lambda p: (p[0], p[1]),
    'r90': lambda p: (-p[1], p[0]),
    'r180': lambda p: (-p[0], -p[1]),
    'r270': lambda p: (p[1], -p[0]),
    'm0': lambda p: (-p[0], p[1]),
    'm90': lambda p: (-p[1], -p[0]),
    'm180': lambda p: (p[0], -p[1]),
    'm270': lambda p: (p[1], p[0]),
}


class ElementError(ValueError):
    pass


@dataclass(frozen=True)
class Port:
    name: str
    at: Point
    # The unit vector pointing out of the element, along the wire that connects to the port.
    facing: Point


@dataclass(frozen=True)
class Period:
    """How many generations apart the signals of an element come: at least so many, or up to the most."""

    least: int
    most: int | None = None

    @classmethod
    def parse(cls, value: int | str) -> Period:
        """A number for exactly so many, as 4, or a range, as 5+ and 4-6."""
        found = re.fullmatch(r'(\d+)(\+|-(\d+))?', str(value))
        if not found:
            raise ElementError(f'period must be a number or a range, as 4, 5+ or 4-6, not {value!r}')
        least = int(found[1])
        most = None if found[2] == '+' else int(found[3] or least)
        if least < 1 or (most is not None and most < least):
            raise ElementError(f'period {value} has nothing in it')
        return cls(least, most)

    def dump(self) -> int | str:
        return self.least if self.exact else str(self)

    def __str__(self) -> str:
        if self.exact:
            return str(self.least)
        return f'{self.least}+' if self.most is None else f'{self.least}-{self.most}'

    def __contains__(self, generations: int) -> bool:
        return self.least <= generations and (self.most is None or generations <= self.most)

    @property
    def exact(self) -> bool:
        return self.least == self.most


@dataclass(frozen=True)
class Variant:
    width: int
    height: int
    cells: Grid
    reserved: frozenset[Point]
    inputs: dict[str, Port]
    outputs: dict[str, Port]
    # Generations from a head on the inputs to a head on the output.
    delay: dict[str, int]
    # The distances of signals that it works with, or exactly the one of the clock inside.
    period: Period | None

    @property
    def clocked(self) -> bool:
        """Whether it sends signals by itself. Electrons that are there only at the start do not."""
        return self.period is not None and self.period.exact and HEAD in self.cells.values()

    def takes(self, generations: int) -> bool:
        """Whether it works with signals so many generations apart."""
        if self.period is None:
            return True
        # What is a multiple of the clock only leaves some of its slots empty.
        return generations % self.period.least == 0 if self.clocked else generations in self.period

    @property
    def ports(self) -> dict[str, Port]:
        return self.inputs | self.outputs

    def oriented(self, orientation: str) -> Variant:
        """Rotate clockwise by the number of degrees, after a horizontal flip for "m"."""
        turn = ORIENTATIONS[orientation]
        corners = [turn((0, 0)), turn((self.width - 1, self.height - 1))]
        x0 = min(x for x, _ in corners)
        y0 = min(y for _, y in corners)

        def move(point: Point) -> Point:
            x, y = turn(point)
            return (x - x0, y - y0)

        def ports(before: dict[str, Port]) -> dict[str, Port]:
            return {n: Port(n, move(p.at), turn(p.facing)) for n, p in before.items()}

        swap = orientation in ('r90', 'r270', 'm90', 'm270')
        return replace(
            self,
            width=self.height if swap else self.width,
            height=self.width if swap else self.height,
            cells=self.cells.map(move),
            reserved=frozenset(map(move, self.reserved)),
            inputs=ports(self.inputs),
            outputs=ports(self.outputs),
        )

    def orientations(self) -> Iterator[tuple[str, Variant]]:
        for name in ORIENTATIONS:
            yield name, self.oriented(name)

    def diagram(self) -> str:
        letters = {p.at: p.name for p in self.ports.values() if len(p.name) == 1}

        def char(point: Point) -> str:
            if self.cells.get(point) == CONDUCTOR:
                return letters.get(point, '#')
            if point in self.cells:
                return {HEAD: '@', TAIL: '*'}[self.cells[point]]
            return '+' if point in self.reserved else '.'

        return '\n'.join(''.join(char((x, y)) for x in range(self.width)) for y in range(self.height))


@dataclass(frozen=True)
class Element:
    name: str
    variants: list[Variant]


def parse_variant(data: dict[str, Any]) -> Variant:
    lines = str(data['diagram']).rstrip('\n').split('\n')
    cells = Grid()
    reserved: set[Point] = set()
    letters: dict[str, list[Point]] = {}
    for y, line in enumerate(lines):
        for x, char in enumerate(line):
            if char in ' .':
                continue
            if char == '+':
                reserved.add((x, y))
                continue
            cells[x, y] = {'@': HEAD, '*': TAIL}.get(char, CONDUCTOR)
            if char not in '@*#':
                letters.setdefault(char, []).append((x, y))
    width, height = max(map(len, lines)), len(lines)

    def port(name: str, spec: Any) -> Port:
        facing: str | None = None
        if isinstance(spec, dict):
            options = cast(dict[str, Any], spec)
            facing = options.get('facing')
            spec = options.get('at', name)
        if isinstance(spec, str):
            found = letters.get(spec, [])
            if len(found) != 1:
                raise ElementError(
                    f'port {name}: {spec!r} must mark exactly one cell of the diagram, it marks {len(found)}'
                )
            at = found[0]
        else:
            at = (int(spec[0]), int(spec[1]))
        if at not in cells:
            raise ElementError(f'port {name}: no conductor at {list(at)}')
        if facing is None:
            edges = {'N': at[1] == 0, 'E': at[0] == width - 1}
            edges |= {'S': at[1] == height - 1, 'W': at[0] == 0}
            sides = [side for side, touches in edges.items() if touches]
            if len(sides) != 1:
                where = 'in a corner' if sides else 'inside the diagram'
                raise ElementError(f'port {name} is {where}: give its facing (N, E, S or W)')
            facing = sides[0]
        if facing not in DIRECTIONS:
            raise ElementError(f'port {name}: facing must be N, E, S or W, not {facing!r}')
        return Port(name, at, DIRECTIONS[facing])

    def ports(specs: list[str] | dict[str, Any] | None) -> dict[str, Port]:
        named: dict[str, Any] = {name: name for name in specs} if isinstance(specs, list) else specs or {}
        return {str(name): port(str(name), spec) for name, spec in named.items()}

    declared: dict[str, Any] = data.get('ports') or {}
    inputs, outputs = ports(declared.get('in')), ports(declared.get('out'))
    if inputs.keys() & outputs.keys():
        raise ElementError(f'both input and output: {sorted(inputs.keys() & outputs.keys())}')
    delay = data.get('delay', {})
    if isinstance(delay, int):
        delay = dict.fromkeys(outputs, delay)
    if delay.keys() != outputs.keys():
        raise ElementError(f'delay must cover the outputs {list(outputs)}, not {list(delay)}')
    period = None if data.get('period') is None else Period.parse(data['period'])
    if period and not inputs and not period.exact:
        raise ElementError(f'without inputs it is a clock, whose period is one number, not {period}')
    return Variant(width, height, cells, frozenset(reserved), inputs, outputs, delay, period)


def load_element(source: str | File) -> Element:
    text = path(source).slurp('UTF-8')
    if text is None:
        raise ElementError(f'{source}: not in UTF-8')
    try:
        data = load(text)
    except Pyjo.Exception.object as error:
        raise ElementError(f'{source}: {str(error).strip()}') from None
    variants: list[Variant] = []
    for number, entry in enumerate(data['entity']):
        try:
            variants.append(parse_variant(entry))
        except ElementError as error:
            raise ElementError(f'{source}: variant {number}: {error}') from None
    return Element(data['name'], variants)


def dump_element(element: Element) -> str:
    return dump({'name': element.name, 'entity': [dump_variant(v) for v in element.variants]})


def dump_variant(variant: Variant) -> dict[str, Any]:
    facings = {vector: side for side, vector in DIRECTIONS.items()}

    def place(port: Port) -> str | list[int]:
        # The letter is not in the diagram where an electron is on the port.
        lettered = len(port.name) == 1 and variant.cells[port.at] == CONDUCTOR
        return port.name if lettered else list(port.at)

    def ports(some: dict[str, Port]) -> dict[str, Any]:
        return {p.name: {'at': place(p), 'facing': facings[p.facing]} for p in some.values()}

    data: dict[str, Any] = {
        'diagram': variant.diagram() + '\n',
        'ports': {'in': ports(variant.inputs), 'out': ports(variant.outputs)},
        'delay': variant.delay,
        'period': variant.period and variant.period.dump(),
    }
    # The short form is enough where the diagram gives the place and the side of each port.
    short = data | {'ports': {'in': list(variant.inputs), 'out': list(variant.outputs)}}
    if len(set(variant.delay.values())) == 1:
        data['delay'] = short['delay'] = next(iter(variant.delay.values()))
    try:
        if parse_variant(short) == variant:
            return short
    except ElementError:
        pass
    return data
