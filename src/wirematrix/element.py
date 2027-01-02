"""Definitions of elements: classes with ports, and shapes as ASCII art with their timing."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from keyword import iskeyword
from textwrap import dedent
from typing import Annotated, Protocol, get_type_hints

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


def oriented(orientation: str, width: int, height: int) -> Callable[[Point], Point]:
    """Where each cell of a diagram of this size goes in an orientation, with the top left corner at (0, 0) again."""
    turn = ORIENTATIONS[orientation]
    corners = [turn((0, 0)), turn((width - 1, height - 1))]
    x0 = min(x for x, _ in corners)
    y0 = min(y for _, y in corners)

    def move(point: Point) -> Point:
        x, y = turn(point)
        return (x - x0, y - y0)

    return move


# The types of the ports in the class of an element: both are bool, and the names tell the direction.
Input = Annotated[bool, 'input']
Output = Annotated[bool, 'output']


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
class Light:
    """A lamp, a bar or a pixel of a shape. A chip has an output in its place, as it cannot shine."""

    # The cell whose signals light it.
    at: Point
    # The ones that only shine. Nothing comes back from them, so all the rest works without them.
    cells: frozenset[Point]
    # Whether it stays lit after the first signal.
    keeps: bool = False
    # How many generations apart the signals are that keep it lit, or 0 as long as it is not in a circuit.
    apart: int = 0

    def moved(self, move: Callable[[Point], Point]) -> Light:
        return replace(self, at=move(self.at), cells=frozenset(map(move, self.cells)))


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
    # The distances of signals that it works with, or exactly the one that it keeps itself.
    period: Period | None
    # Whether it works in each period, with or without signals, as one with a clock or a memory inside.
    clocked: bool = False
    # What one can look at, by name. A single light of an element has none.
    lights: dict[str, Light] = field(default_factory=dict[str, Light])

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
        move = oriented(orientation, self.width, self.height)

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
            lights={name: light.moved(move) for name, light in self.lights.items()},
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


@dataclass(frozen=True, kw_only=True)
class Shape:
    """A diagram with its timing, as the class of an element has it in shapes.

    A port is the letter of its name in the diagram, or a cell given in at. Its wire comes from
    the edge that it is on, or from the side given in facing.
    """

    diagram: str = field(kw_only=False)
    delay: int | Mapping[str, int]
    period: int | str | None = None
    at: Mapping[str, Point] = field(default_factory=dict[str, Point])
    facing: Mapping[str, str] = field(default_factory=dict[str, str])
    light: Light | None = None

    def variant(self, inputs: list[str], outputs: list[str]) -> Variant:
        lines = dedent(self.diagram).strip('\n').rstrip().split('\n')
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
        names = [*inputs, *outputs]
        for what in (letters, self.at, self.facing):
            if what.keys() - set(names):
                raise ElementError(f'not a port of the class: {", ".join(sorted(what.keys() - set(names)))}')

        def port(name: str) -> Port:
            if name in self.at:
                at = self.at[name]
            else:
                found = letters.get(name, [])
                if len(found) != 1:
                    raise ElementError(f'port {name} must mark exactly one cell of the diagram, it marks {len(found)}')
                at = found[0]
            if at not in cells:
                raise ElementError(f'port {name}: no conductor at {at}')
            sides = edges(at, width, height)
            if name not in self.facing and len(sides) != 1:
                where = 'in a corner' if sides else 'inside the diagram'
                raise ElementError(f'port {name} is {where}: give its facing (N, E, S or W)')
            facing = self.facing.get(name) or sides[0]
            if facing not in DIRECTIONS:
                raise ElementError(f'port {name}: facing must be N, E, S or W, not {facing!r}')
            return Port(name, at, DIRECTIONS[facing])

        delay = dict.fromkeys(outputs, self.delay) if isinstance(self.delay, int) else dict(self.delay)
        if delay.keys() != set(outputs):
            raise ElementError(f'delay must cover the outputs {outputs}, not {list(delay)}')
        period = None if self.period is None else Period.parse(self.period)
        if period and not inputs and not period.exact:
            raise ElementError(f'without inputs it is a clock, whose period is one number, not {period}')
        ports = {name: port(name) for name in names}
        return Variant(
            width,
            height,
            cells,
            frozenset(reserved),
            {name: ports[name] for name in inputs},
            {name: ports[name] for name in outputs},
            delay,
            period,
            clocked=period is not None and period.exact,
            lights={'': self.light} if self.light else {},
        )


def edges(at: Point, width: int, height: int) -> list[str]:
    """The sides of a diagram that a cell is on."""
    x, y = at
    touches = {'N': y == 0, 'E': x == width - 1, 'S': y == height - 1, 'W': x == 0}
    return [side for side, there in touches.items() if there]


class Form(Protocol):
    """What the list shapes of a class has: a Shape, or a Composite of other elements."""

    def variant(self, inputs: list[str], outputs: list[str]) -> Variant: ...


def define(what: object, shapes: Sequence[Form]) -> Element:
    """The element of a class, or of its object, with the ports that it declares as Input and Output."""
    kind = what if isinstance(what, type) else type(what)
    hints = get_type_hints(kind, include_extras=True)
    inputs, outputs = ([name for name, hint in hints.items() if hint == way] for way in (Input, Output))
    variants: list[Variant] = []
    for number, shape in enumerate(shapes):
        try:
            variants.append(shape.variant(inputs, outputs))
        except ElementError as error:
            raise ElementError(f'{kind.__name__}, shape {number}: {error}') from None
    if not variants:
        raise ElementError(f'{kind.__name__} has no shapes')
    return Element(kind.__name__, variants)


def write_class(name: str, variant: Variant, logic: list[str]) -> str:
    """The source of a class with one shape and the lines of its logic()."""
    for word in (name, *variant.ports):
        if not word.isidentifier() or iskeyword(word):
            raise ElementError(f'{word!r} cannot be a name in Python')
    delays = set(variant.delay.values())
    options: list[tuple[str, object]] = [('delay', delays.pop() if len(delays) == 1 else variant.delay)]
    if variant.period:
        options.append(('period', variant.period.least if variant.period.exact else str(variant.period)))
    # The letter is not in the diagram where an electron is on the port.
    at = {p.name: p.at for p in variant.ports.values() if len(p.name) > 1 or variant.cells[p.at] != CONDUCTOR}
    sides = {vector: side for side, vector in DIRECTIONS.items()}
    facing = {
        p.name: sides[p.facing]
        for p in variant.ports.values()
        if edges(p.at, variant.width, variant.height) != [sides[p.facing]]
    }
    options += [(key, value) for key, value in (('at', at), ('facing', facing)) if value]
    body = [f'{port}: {way}' for way, some in (('Input', variant.inputs), ('Output', variant.outputs)) for port in some]
    body += ['', 'shapes = [', '    Shape(', '        """']
    body += [f'        {line}' for line in variant.diagram().split('\n')]
    body += ['        """,', *(f'        {key}={value!r},' for key, value in options), '    ),', ']', '']
    body += ['def logic(self) -> None:', *(f'    {line}' for line in logic)]
    used = [kind for kind, some in (('Input', variant.inputs), ('Output', variant.outputs)) if some]
    head = [f'from wirematrix import {", ".join([*used, "Shape"])}', '', '', f'class {name}:']
    return '\n'.join([*head, *(f'    {line}'.rstrip() for line in body)]) + '\n'
