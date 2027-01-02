"""Circuits as drawings in SVG: the elements in their places and the ways of the wires, without cells."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Iterator
from html import escape
from itertools import combinations, pairwise

from .circuit import Circuit, Endpoint, Label, Part
from .colours import Colours
from .element import Port, oriented
from .entity import Entity
from .grid import Point
from .mermaid import DATA, LAMPS, TELLING, Flowchart, named, says, titled
from .wire import Wire

type Move = Callable[[Point], Point]
# The left, top, right and bottom edges.
type Box = tuple[float, float, float, float]

# The pixels of a cell, at the size that a picture has at first.
SCALE = 3
# The sizes of letters in cells, and how wide capitals, digits and the others are in comparison.
LARGEST, SMALL, SMALLEST, NAME, FRAME, PIN = 8.0, 3.5, 2.5, 4.0, 6.0, 6.0
CAPITALS, OTHERS = 0.74, 0.56
# The part of this size that a capital letter is high.
CAPITAL = 0.72
# From one line to the next.
SPACED = 1.1
# The labels have letters of 3x5 cells there, 4 apart.
LETTER, LINE, HIGH = 4, 6, 5
# An element with sides from so many cells on has room for the names of its ports.
ROOMY = 20
WIRE = f'#{bytes(Colours().wire).hex()}'
STYLE = f"""\
text {{ font-family: Helvetica, Arial, sans-serif; fill: #222; text-anchor: middle; dominant-baseline: central }}
.element {{ fill: #f4f4f4; stroke: #444; stroke-width: .5 }}
.lamp {{ fill: #ffe066; stroke: #b08800; stroke-width: .5 }}
.data {{ fill: #f3e6d3; stroke: {WIRE}; stroke-width: .5 }}
.frame {{ fill: none; stroke: #888; stroke-width: .5; stroke-dasharray: 3 2 }}
.wire {{ fill: none; stroke: {WIRE}; stroke-linejoin: round; stroke-linecap: round }}
.end {{ fill: {WIRE} }}
.port {{ fill: #666 }}
.pin {{ fill: #0550ae; font-weight: bold }}
.label {{ paint-order: stroke; stroke: #fff; stroke-width: 1.2; stroke-linejoin: round }}"""


def to_svg(circuit: Circuit) -> str:
    """The drawing of a circuit, which is compiled for it."""
    return '\n'.join(Drawing(circuit).lines()) + '\n'


def short(number: float) -> str:
    return f'{number:.2f}'.rstrip('0').rstrip('.')


def wide(text: str) -> float:
    """How wide a text is with letters of the size 1, or a bit less."""
    return sum(CAPITALS if char.isupper() or char.isdigit() else OTHERS for char in text)


def broken(text: str) -> Iterator[list[str]]:
    """The text in one line, in two and in three, each as narrow as it gets."""
    cuts = [found.start() for found in re.finditer(r'(?<=\S)(?=\s)|(?<=[a-z])(?=[A-Z])(?!Flop)', text)]
    for count in range(3):
        ways = [
            [text[start:end].strip() for start, end in pairwise([0, *some, len(text)])]
            for some in combinations(cuts, count)
        ]
        if ways:
            yield min(ways, key=lambda lines: max(map(wide, lines)))


def written(text: str, x: float, y: float, size: float, more: str = '') -> str:
    return f'<text x="{short(x)}" y="{short(y)}" font-size="{short(size)}"{more}>{escape(text, quote=False)}</text>'


def straight(path: list[Point]) -> Iterator[Point]:
    """Only the cells where a way begins, turns and ends."""
    yield path[0]
    for (ax, ay), (bx, by), (cx, cy) in zip(path, path[1:], path[2:], strict=False):
        if (bx - ax, by - ay) != (cx - bx, cy - by):
            yield (bx, by)
    if len(path) > 1:
        yield path[-1]


def turned(x: float, y: float) -> str:
    """A text that goes upwards."""
    return f' transform="rotate(-90 {short(x)} {short(y)})"'


def line(points: Iterable[Point], title: str) -> str:
    """A wire over the middle of these cells."""
    ends = ' '.join(f'{x + 0.5},{y + 0.5}' for x, y in points)
    return f'<polyline class="wire" points="{ends}"><title>{escape(title, quote=False)}</title></polyline>'


def dot(at: Point) -> str:
    """Where a signal comes out, or where wires part."""
    return f'<circle class="end" cx="{at[0] + 0.5}" cy="{at[1] + 0.5}" r="1"/>'


def arrow(port: Port) -> str:
    """A triangle that points into the element, where a signal comes in."""
    (x, y), (dx, dy) = port.at, port.facing
    corners = [(-1.0, 0.0), (1.0, 1.2), (1.0, -1.2)]
    points = ' '.join(
        f'{short(x + 0.5 + out * dx + side * dy)},{short(y + 0.5 + out * dy + side * dx)}' for out, side in corners
    )
    return f'<polygon class="end" points="{points}"/>'


def around(there: Move, points: Iterable[Point]) -> Box:
    """The edges of what has these cells."""
    xs, ys = zip(*map(there, points), strict=True)
    return (min(xs), min(ys), max(xs) + 1, max(ys) + 1)


def rectangle(kind: str, box: Box, title: str = '') -> str:
    x0, y0, x1, y1 = box
    return f'<rect class="{kind}" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}">{title}</rect>'


def room(lines: list[str], width: float, height: float) -> float:
    """How large the letters can be."""
    return min((width - 1.5) / max(map(wide, lines)), (height - 1) / (SPACED * len(lines)))


def inside(box: Box, other: Box, more: float = 0) -> bool:
    """Whether it is in the other one, or not farther out of it than so much."""
    return (
        other[0] - more <= box[0]
        and other[1] - more <= box[1]
        and box[2] <= other[2] + more
        and box[3] <= other[3] + more
    )


def apart(box: Box, other: Box) -> bool:
    return box[2] <= other[0] or other[2] <= box[0] or box[3] <= other[1] or other[3] <= box[1]


def beside(port: Port) -> Box:
    """Where the name of a port goes, on the other side of its wire."""
    (x, y), (dx, dy) = port.at, port.facing
    width = wide(port.name) * NAME
    away = (width if dx else NAME) / 2 + 2
    x, y = x + 0.5 - dx * away, y + 0.5 - dy * away
    return (x - width / 2, y - NAME / 2, x + width / 2, y + NAME / 2)


def roomy(ports: list[Port], box: Box) -> list[Port]:
    """The ports whose names fit into the element. There are none when those of one side do not fit beside each other."""
    if min(box[2] - box[0], box[3] - box[1]) < ROOMY:
        return []
    found: list[Port] = []
    for port in ports:
        others = [other for other in found if not apart(beside(port), beside(other))]
        if any(other.facing == port.facing for other in others):
            return []
        if not others and inside(beside(port), box, 1):
            found.append(port)
    return found


def smallest(pins: Iterable[Port]) -> float:
    """The size of letters with which the names of pins that are close to each other do not meet."""
    size = PIN
    for one, other in combinations(pins, 2):
        if one.facing == other.facing:
            (ax, ay), (bx, by) = one.at, other.at
            needed = CAPITAL + 0.1 if one.facing[0] else (wide(one.name) + wide(other.name)) / 2 + 0.3
            size = min(size, (abs(ay - by) if one.facing[0] else abs(ax - bx)) / needed)
    return max(size, SMALLEST)


def with_labels(name: str, labels: list[str]) -> str:
    return ' '.join([name, *(f'({label})' for label in labels)])


class Drawing:
    """Each element as a box with its name, and each wire as a line from a dot to a triangle.

    The names and labels are the ones of a flowchart. A label that does not fit into its element stands where it is among the cells.
    """

    def __init__(self, circuit: Circuit) -> None:
        self.circuit = circuit
        self.shape = circuit.element.variants[0]
        self.chart = Flowchart(circuit)
        self.places: dict[Part | Label, Box] = {}
        # The ports and pins with a wire.
        self.wired: set[Endpoint] = set()
        # The cells of the wires, and the names of the frames, which are written when all the rest is there.
        self.cells: set[Point] = set()
        self.frames: list[tuple[str, Box, bool]] = []
        self._find(circuit, self._inner)
        pins = {pin: name for name, pin in circuit.pins.items()}
        # The labels that are written already, or that only repeat the name of a pin.
        self.done = {
            label
            for label in circuit.written
            if isinstance(label.about, Endpoint) and pins.get(label.about, '').lower() == label.text.lower()
        }

    def _inner(self, point: Point) -> Point:
        x, y = self.circuit.corner
        return (point[0] - x, point[1] - y)

    def lines(self) -> Iterator[str]:
        longest = max(map(wide, self.circuit.pins), default=0)
        margin = 4 + round(longest * PIN + 4 if longest else 0)
        width, height = self.shape.width + 2 * margin, self.shape.height + 2 * margin
        yield (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-margin} {-margin} {width} {height}" '
            f'width="{width * SCALE}" height="{height * SCALE}">'
        )
        yield f'<title>{escape(self.circuit.name, quote=False)}</title>'
        yield f'<style>\n{STYLE}\n</style>'
        # Without it the lines would be on a dark ground in some viewers.
        yield f'<rect x="{-margin}" y="{-margin}" width="{width}" height="{height}" fill="#fff"/>'
        yield from self._circuit(self.circuit, self._inner)
        for text, box, below in self.frames:
            yield self.title(text, box, below)
        size = smallest(self.shape.ports.values())
        for name, port in self.shape.ports.items():
            (px, py), (dx, dy) = port.at, port.facing
            away = (wide(name) * size if dx else size) / 2 + 3
            yield written(name, px + 0.5 + dx * away, py + 0.5 + dy * away, size, ' class="pin"')
        yield '</svg>'

    def _find(self, circuit: Circuit, move: Move) -> None:
        """Where all the labels are, and the elements."""
        self.wired |= {end for link in circuit.connections for end in (link.source, link.sink)}
        for label in circuit.written:
            if label.place:
                x, y = label.place
                lines = label.text.split('\n')
                right, bottom = x + max(map(len, lines)) * LETTER - 2, y + len(lines) * LINE - 2
                self.places[label] = around(move, [(x, y), (right, bottom)])
        for part in circuit.parts:
            there = self._moved(part, move)
            self.places[part] = around(there, [(0, 0), (part.variant.width - 1, part.variant.height - 1)])
            if isinstance(part.entity, Circuit):
                self._find(part.entity, self._nested(part, part.entity, there))

    def _nested(self, part: Part, circuit: Circuit, there: Move) -> Move:
        """Where the cells of a circuit in another one are, from their places in its own coordinates."""
        shape, (x, y) = circuit.element.variants[0], circuit.corner
        turn = oriented(part.orientation, shape.width, shape.height)
        return lambda point: there(turn((point[0] - x, point[1] - y)))

    def _circuit(self, circuit: Circuit, move: Move, depth: int = 0) -> Iterator[str]:
        placed = [(part, self._moved(part, move)) for part in circuit.parts]
        # The boxes are below the wires, as there is a way through their empty corners.
        for part, there in placed:
            if isinstance(part.entity, Circuit):
                yield from self._frame(part, part.entity, there, depth)
            else:
                yield from self._body(part, part.entity, there)
        yield from self._wires(circuit, move)
        # The small ones first, as their labels go into them and leave the place where they were to the large ones.
        for part, there in sorted(placed, key=lambda one: one[0].variant.width * one[0].variant.height):
            labels = {label for label in circuit.written if label.about in {part, *part.ports.values()}}
            if isinstance(part.entity, Circuit):
                self.done |= labels
            else:
                yield from self._details(part, part.entity, there, labels)
        for label in circuit.written:
            if label not in self.done and label.place:
                yield from self._label(label.text, label.place, move)

    def _moved(self, part: Part, move: Move) -> Move:
        x, y = part.at
        return lambda point: move((point[0] + x, point[1] + y))

    def _wires(self, circuit: Circuit, move: Move) -> Iterator[str]:
        there: dict[Endpoint, set[Point]] = {}
        for link, path in circuit.paths.items():
            drawn = there.setdefault(link.source, set())
            # What it shares with the wires before is there already, up to the cell where they part.
            shared = max((step for step, point in enumerate(path) if point in drawn), default=0)
            drawn.update(path)
            self.cells.update(map(move, path))
            yield line(map(move, straight(path[shared:])), f'{link.name}, {len(path) - 1} generations')
            if shared:
                yield dot(move(path[shared]))

    def _label(self, text: str, place: Point, move: Move) -> Iterator[str]:
        """A label in its own place, as large as it is there."""
        across = move((place[0] + 1, place[1]))[0] != move(place)[0]
        for row, words in enumerate(text.split('\n')):
            (ax, ay), (bx, by) = (
                move((place[0] + dx, place[1] + row * LINE + dy))
                for dx, dy in ((0, 0), (len(words) * LETTER - 2, HIGH - 1))
            )
            middle = (ax + bx + 1) / 2, (ay + by + 1) / 2
            yield written(words, *middle, HIGH / CAPITAL, f' class="label"{"" if across else turned(*middle)}')

    def _body(self, part: Part, entity: Entity, there: Move) -> Iterator[str]:
        if isinstance(entity.instance, Wire) and not entity.figure:
            return
        box = self.places[part]
        title = f'<title>{escape(part.name, quote=False)}</title>'
        if entity.figure in LAMPS:
            x0, y0, x1, y1 = box
            centre = f'cx="{short((x0 + x1) / 2)}" cy="{short((y0 + y1) / 2)}"'
            radius = min(x1 - x0, y1 - y0) / 2
            for size in [radius, radius - 1.5] if entity.figure == 'dbl-circ' else [radius]:
                yield f'<circle class="lamp" {centre} r="{short(size)}">{title}</circle>'
            return
        yield rectangle('data' if entity.figure in DATA else 'element', box, title)
        # The bars of a display, or its pixels.
        for light in part.variant.lights.values():
            yield rectangle('lamp', around(there, light.cells))

    def _details(self, part: Part, entity: Entity, there: Move, labels: set[Label]) -> Iterator[str]:
        """The ports of an element and its name, and the way of a signal that only goes through."""
        shape, wire = part.variant, entity.instance
        if isinstance(wire, Wire) and not entity.figure:
            turn = oriented(part.orientation, *wire.size)
            path = [there(turn((x - wire.at[0], y - wire.at[1]))) for x, y in wire.path]
            yield line(straight(path), part.name)
            return
        box = self.places[part]
        ends: dict[str, Port] = {}
        for name, port in shape.ports.items():
            (px, py), (qx, qy) = there(port.at), there((port.at[0] + port.facing[0], port.at[1] + port.facing[1]))
            ends[name] = Port(name, (px, py), (qx - px, qy - py))
        # A lamp hangs on a wire that goes on behind it.
        passes = {'Y': 'A'} if entity.figure in LAMPS else entity.passes
        for output, name in passes.items():
            if name in ends and output in ends:
                yield line([ends[name].at, ends[output].at], f'{part.name}, {name} to {output}')
        for name, port in ends.items():
            yield dot(port.at) if name in shape.outputs else arrow(port)
        # Where there is more than one to choose from, and the ones without a wire only if the others leave room for them.
        many = [ends[name] for some in (entity.input, entity.output) if len(some) > 1 for name in some if name in ends]
        names = roomy(sorted(many, key=lambda port: part.ports[port.name] not in self.wired), box)
        for port in names:
            x0, y0, x1, y1 = beside(port)
            yield written(port.name, (x0 + x1) / 2, (y0 + y1) / 2, NAME, ' class="port"')
        if self.chart.drawn(part):
            margin = max((wide(port.name) * NAME + 2 for port in names if port.facing[0]), default=0)
            yield from self._name(part, entity, there, margin, labels)
        else:
            self.done |= {label for label in labels if says(part.name, label.text)}

    def _frame(self, part: Part, circuit: Circuit, there: Move, depth: int) -> Iterator[str]:
        """A circuit in another one, with all that is in it."""
        box = self.places[part]
        yield rectangle('frame', box)
        yield from self._circuit(circuit, self._nested(part, circuit, there), depth + 1)
        text = with_labels(*named(circuit.name, self.chart.labels.get(part, [])))
        # Two frames may begin in the same corner, so the names of the inner ones are at the bottom.
        self.frames.append((text, box, depth % 2 == 1))

    def title(self, text: str, box: Box, below: bool) -> str:
        """The name of a frame at its edge, at the first place where it covers as little as possible."""
        x0, y0, x1, y1 = box
        width = wide(text) * FRAME
        taken = [
            place
            for what, place in self.places.items()
            if isinstance(what, Label) or not isinstance(what.entity, Circuit)
        ]

        def covered(place: Box) -> tuple[int, int]:
            left, top, right, bottom = place
            return (
                sum(not apart(place, other) for other in taken),
                sum(left - 1 < x < right and top - 1 < y < bottom for x, y in self.cells),
            )

        tops = [y0 - FRAME - 1, y1 + 1]
        places = [
            (x0 + step, top, x0 + step + width, top + FRAME)
            for top in (reversed(tops) if below else tops)
            for step in range(max(1, int(x1 - x0 - width)))
        ]
        left, top, right, bottom = min(places, key=covered)
        return written(text, (left + right) / 2, (top + bottom) / 2, FRAME, ' class="label"')

    def _free(self, part: Part, there: Move, labels: set[Label]) -> Box:
        """The part of an element where its name can go: above or below all that is in it, as the picture of a display."""
        x0, y0, x1, y1 = self.places[part]
        # The edge of an element that is over most of it at the top or at the bottom would go through the name.
        for what, place in self.places.items():
            if what is part or not isinstance(what, Part) or isinstance(what.entity, Circuit | Wire):
                continue
            if min(x1, place[2]) - max(x0, place[0]) > (x1 - x0) / 2:
                if place[1] < y0 < place[3] < (y0 + y1) / 2:
                    y0 = place[3]
                elif (y0 + y1) / 2 < place[1] < y1 < place[3]:
                    y1 = place[1]
        box = (x0, y0, x1, y1)
        others = [
            place
            for what, place in self.places.items()
            if what is not part and what not in labels | self.done and inside(place, box)
        ]
        lights = [point for light in part.variant.lights.values() for point in light.cells]
        if lights:
            _, top, _, bottom = picture = around(there, lights)
            # The light of a pixel is all that there is, so its name has to be on it.
            if max(top - y0, y1 - bottom) > ROOMY:
                others.append(picture)
        if not others:
            return box
        top, bottom = min(place[1] for place in others), max(place[3] for place in others)
        return (x0, y0, x1, top) if top - y0 >= y1 - bottom else (x0, bottom, x1, y1)

    def _name(self, part: Part, entity: Entity, there: Move, margin: float, labels: set[Label]) -> Iterator[str]:
        """What the element is called, with its labels when there is room, or else only its name or its symbol."""
        about = self.chart.labels.get(part, [])
        if entity.figure in LAMPS or (entity.figure in TELLING and about):
            whole, parts = [', '.join(about)], list[str]()
        else:
            full, more = named(entity.role, about)
            whole = [with_labels(titled(full, entity.symbol), more), with_labels(full, more)]
            # The letters after FlipFlop are what is written on one.
            parts = [full, entity.symbol or full.removeprefix('FlipFlop')]
            if not more:
                whole.append(entity.symbol)

        def fit(texts: list[str], least: float, box: Box) -> list[str]:
            x0, y0, x1, y1 = box
            width, height, middle = x1 - x0 - 2 * margin, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2)
            for text in filter(None, texts):
                for across, up, upwards in ((width, height, False), (height, width, True)):
                    size, lines = max(
                        ((min(room(lines, across, up), LARGEST), lines) for lines in broken(text)),
                        key=lambda way: way[0],
                    )
                    if size >= least:
                        more = turned(*middle) if upwards else ''
                        first = middle[1] - (len(lines) - 1) / 2 * size * SPACED
                        return [
                            written(line, middle[0], first + row * size * SPACED, size, more)
                            for row, line in enumerate(lines)
                        ]
            return []

        found = fit(whole, SMALL, self._free(part, there, labels))
        if found or not about:
            self.done |= labels
        # What is left out here is beside the element, or in it where the name would be, but for what only says the same.
        same = {label for label in labels if parts and label.text.lower() == parts[-1].lower()}
        free = self._free(part, there, same)
        found = found or fit(parts, SMALL, free) or fit(parts[-1:], SMALLEST, free)
        if found:
            self.done |= same
        yield from found
