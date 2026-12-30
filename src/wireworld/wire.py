"""Wires: the first element whose class makes its cells, in place of a diagram."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from collections.abc import Set as AbstractSet
from itertools import pairwise

from .element import DIRECTIONS, Element, Input, Output, Period, Port, Variant
from .grid import CONDUCTOR, HEAD, NEIGHBOURS, TAIL, Grid, Layout, Point

# A head, its tail and the recovering cell: signals cannot follow closer than that.
WIRE_PERIOD = 3


# The smallest and the largest x and y: x0, y0, x1, y1.
type Bounds = tuple[int, int, int, int]

# A path from its end back to its start, as nested pairs, with the cells as numbers of a Field.
type Back = tuple[int, Back | None]


class RouteError(ValueError):
    pass


def around(point: Point) -> set[Point]:
    return {(point[0] + dx, point[1] + dy) for dx, dy in NEIGHBOURS}


def touches_itself(path: list[Point]) -> bool:
    """Whether a signal has another way than from each cell to the next one."""
    index = {point: i for i, point in enumerate(path)}
    if len(index) != len(path):
        return True
    return any(
        {index[p] for p in around(point) if p in index} != {j for j in (i - 1, i + 1) if 0 <= j < len(path)}
        for point, i in index.items()
    )


class Wire:
    """A wire along the cells of a path, from A to Y.

    Electrons are numbers of steps from A, at least 1: the tail is one step behind the head.
    """

    A: Input
    Y: Output

    def __init__(self, path: list[Point], electrons: Iterable[int] = ()) -> None:
        if touches_itself(path):
            raise RouteError('the wire is broken or touches itself')
        self.path = path
        self.electrons = tuple(electrons)
        for step in self.electrons:
            if not 1 <= step < len(path):
                raise ValueError(f'no step {step} on a wire of {len(path) - 1} steps')
        # The ends belong to the elements that the wire joins, with cells of theirs around.
        ends = around(path[0]) | around(path[-1])
        self._reserved = {p for cell in path for p in around(cell)} - ends - set(path)
        # Where the top left corner of the element is, in the coordinates of the path.
        x0, y0, x1, y1 = Grid(dict.fromkeys(self._reserved | set(path), CONDUCTOR)).bounds()
        self.at = (x0, y0)
        self.size = (x1 - x0 + 1, y1 - y0 + 1)

    @property
    def element(self) -> Element:
        cells = [(x - self.at[0], y - self.at[1]) for x, y in self.path]
        reserved = {(x - self.at[0], y - self.at[1]) for x, y in self._reserved}

        states = Grid(dict.fromkeys(cells, CONDUCTOR))
        for step in self.electrons:
            states[cells[step]] = HEAD
            states[cells[step - 1]] = TAIL

        def outwards(end: Point, inner: Point, default: str) -> Point:
            dx, dy = end[0] - inner[0], end[1] - inner[1]
            return (dx, 0) if dx else (0, dy) if dy else DIRECTIONS[default]

        variant = Variant(
            width=self.size[0],
            height=self.size[1],
            cells=states,
            reserved=frozenset(reserved),
            inputs={'A': Port('A', cells[0], outwards(cells[0], cells[min(1, len(cells) - 1)], 'W'))},
            outputs={'Y': Port('Y', cells[-1], outwards(cells[-1], cells[max(-2, -len(cells))], 'E'))},
            delay={'Y': len(cells) - 1},
            period=Period(WIRE_PERIOD),
        )
        return Element(type(self).__name__, [variant])

    def logic(self) -> None:
        self.Y = self.A


class Net:
    """The wires from one source, which share their cells until they part.

    Paths all start in the source. A signal goes along all of them as a wave, so each cell has
    its number of steps from the source, whichever path it is on.
    """

    def __init__(self, paths: list[list[Point]]) -> None:
        self.paths = paths
        cells = {point for path in paths for point in path}
        start = paths[0][0]
        self.steps = {start: 0}
        front = [start]
        while front:
            reached = {p for point in front for p in around(point) if p in cells and p not in self.steps}
            self.steps |= dict.fromkeys(reached, self.steps[front[0]] + 1)
            front = list(reached)
        if any(self.steps.get(point) != i for path in paths for i, point in enumerate(path)):
            raise RouteError('the wire is broken or touches itself')
        # A conductor with three heads around stays a conductor.
        if any(len(self._beside(point, -1)) > 2 for point in cells):
            raise RouteError('too many wires meet in one cell')

    def _beside(self, point: Point, further: int) -> set[Point]:
        step = self.steps[point] + further
        return {p for p in around(point) if self.steps.get(p) == step}

    def place(self, layout: Layout) -> None:
        # The ends belong to the elements that the wires join, with cells of theirs around.
        ends = {end for path in self.paths for end in (path[0], path[-1])}
        near = {p for point in self.steps for p in around(point)}
        reserved = near - {p for end in ends for p in around(end)} - self.steps.keys()
        layout.add(dict.fromkeys(self.steps, CONDUCTOR), reserved, ends)

    def electron(self, path: list[Point], step: int) -> tuple[Point, Point]:
        """The cells of the head and the tail of an electron so many steps along a path."""
        if not 1 <= step < len(path):
            raise ValueError(f'no step {step} on a wire of {len(path) - 1} steps')
        head, tail = path[step], path[step - 1]
        # Where wires part they touch, and an electron on one of them would get to the others.
        if (
            self._beside(head, -1) != {tail}
            or self._beside(head, 0)
            or any(self._beside(after, -1) != {head} for after in self._beside(head, 1))
        ):
            raise ValueError(f'step {step} is too close to where the wires part')
        return head, tail


def obstacles(layout: Layout, start: Point, end: Point) -> set[Point]:
    """The cells that a wire from start to end cannot take."""
    ends = {start, end}
    # Any conductor of the layout next to the wire would take its signals, except for the ends.
    free = {
        point
        for point in around(start) | around(end)
        if point not in layout.reserved
        and point not in layout.cells
        and not any(p in layout.cells and p not in ends for p in around(point))
    }
    return layout.beside.union(layout.reserved, layout.cells) - free - ends


class Field:
    """The cells within limits as the bits of a number, so that a wave moves over all of them at once."""

    def __init__(self, limits: Bounds) -> None:
        self.x0, self.y0, self.x1, self.y1 = limits
        # One column more, which is never free, keeps the rows apart.
        self.width = self.x1 - self.x0 + 2
        self.steps = [dy * self.width + dx for dx, dy in NEIGHBOURS]

    def index(self, point: Point) -> int:
        return (point[1] - self.y0) * self.width + point[0] - self.x0

    def point(self, index: int) -> Point:
        y, x = divmod(index, self.width)
        return (x + self.x0, y + self.y0)

    def inside(self, points: Iterable[Point]) -> list[int]:
        x0, y0, x1, y1, width = self.x0, self.y0, self.x1, self.y1, self.width
        return [(y - y0) * width + x - x0 for x, y in points if x0 <= x <= x1 and y0 <= y <= y1]

    def bits(self, points: Iterable[Point], others: bool = False) -> int:
        """The number with the bits of the points, or of all the others."""
        # The digits are from the highest bit, so the index counts from the end.
        rows = self.y1 - self.y0 + 1
        digits = bytearray((b'0' + b'1' * (self.width - 1) if others else b'0' * self.width) * rows)
        digit = ord('0' if others else '1')
        for index in self.inside(points):
            digits[~index] = digit
        return int(digits, 2)

    def points(self, bits: int) -> Iterator[Point]:
        while bits:
            index = bits.bit_length() - 1
            bits ^= 1 << index
            yield self.point(index)

    def wave(self, front: int) -> int:
        """The front with all the cells around it."""
        front |= front << 1 | front >> 1
        return front | front << self.width | front >> self.width


def route(layout: Layout, start: Point, end: Point, limits: Bounds | None = None) -> list[Point]:
    """The path of the fastest wire from start to end, with the fewest turns.

    A signal moves to any of the 8 neighbours in one generation, so diagonals are as good as
    straight lines. A shortest path never touches itself, as that would be a shortcut. It stays
    within the limits, which are the bounds of the layout by default.
    """
    field = Field(limits or layout.bounds())
    free = field.bits(obstacles(layout, start, end), others=True)
    goal, front = field.bits([start]), field.bits([end])

    # The cells by their steps to the end, as far as the start.
    waves = [front]
    while front and not front & goal:
        free &= ~front
        front = field.wave(front) & free
        waves.append(front)
    if not front:
        raise RouteError(f'no way from {start} to {end}')
    return _walk(field, start, waves[:-1])


def _walk(field: Field, start: Point, waves: list[int]) -> list[Point]:
    """The path with the fewest turns to the end, given the cells by the steps that are left from them."""
    # One row more, as the cells of the last one have neighbours there.
    size = field.width * (field.y1 - field.y0 + 2) // 8 + 1
    # All the shortest paths step by step: for each cell and the direction the wire came from,
    # the turns until there and the path back.
    ways: dict[tuple[int, int], tuple[int, Back]] = {(field.index(start), 0): (0, (field.index(start), None))}
    for wave in reversed(waves):
        cells = wave.to_bytes(size, 'little')
        further: dict[tuple[int, int], tuple[int, Back]] = {}
        # Wires come to a cell from a few directions, and go on to the same ones.
        onwards: dict[int, list[tuple[int, int]]] = {}
        for (index, heading), (turns, back) in ways.items():
            if index not in onwards:
                onwards[index] = [
                    (after, step)
                    for step in field.steps
                    if (after := index + step) >= 0 and cells[after >> 3] >> (after & 7) & 1
                ]
            for way in onwards[index]:
                count = turns if heading in (0, way[1]) else turns + 1
                if way not in further or count < further[way][0]:
                    further[way] = (count, (way[0], back))
        ways = further
    back: Back | None = min(ways.values(), key=lambda way: way[0])[1]
    path: list[Point] = []
    while back:
        path.append(field.point(back[0]))
        back = back[1]
    return path[::-1]


def branch(layout: Layout, net: Net, end: Point, limits: Bounds | None = None, early: bool = False) -> list[Point]:
    """The path of the fastest wire from the source of a net to end, which starts along its paths.

    The layout is without the net. Of equally fast ways it takes the one that parts from them as
    late as possible, or early, which leaves more of the wire to make longer.
    """
    start = net.paths[0][0]
    field = Field(limits or layout.bounds())
    blocked = obstacles(layout, start, end) | net.steps.keys()
    free = field.bits(blocked, others=True)
    # Where the wire can part. Only its first cell apart from the paths is beside them.
    beside = field.bits(p for point in net.steps for p in around(point)) & free

    # The cells apart from the paths by their steps to the end, and those where the wire can part.
    waves: list[int] = []
    parts: list[tuple[int, int, Point, int]] = []
    front = field.bits([end])
    left = 0
    while front and (not parts or left < min(parts)[0]):
        free &= ~front
        for point in field.points(front & beside):
            step = min(net.steps[p] for p in around(point) if p in net.steps) + 1
            parts.append((step + left, step if early else -step, point, left))
        waves.append(front & ~beside)
        front = field.wave(waves[-1]) & free
        left += 1
    for _, order, point, left in sorted(parts):
        step = abs(order)
        near = around(point)
        before = next(path[:step] for path in net.paths if len(path) >= step and path[step - 1] in near)
        path = before + _walk(field, point, waves[:left])
        try:
            Net([*net.paths, path])
        except RouteError:
            continue
        return path
    raise RouteError(f'no way from {start} to {end}')


def loop_span(steps: int) -> int:
    """The length of the straight part that a loop replaces."""
    return 5 if steps % 2 else 4


def loop(steps: int, start: Point, along: Point = (1, 0), up: Point = (0, -1)) -> list[Point]:
    """The cells that make a straight part longer by steps, without its first and last one.

    They go up, over and down again. The two sides have to be two cells apart, so that the
    signal does not jump between them:

        even    .#.     odd    .#..
                #.#            #.#.
                #.#            #.#.
               #...#          #..#.#
                                  .#
    """
    height = steps // 2 + 1
    shape = [(1, i) for i in range(1, height + 1)] + [(2, height + 1)]
    if steps % 2:
        shape += [(3, i) for i in range(height, -1, -1)] + [(4, -1)]
    else:
        shape += [(3, i) for i in range(height, 0, -1)]
    return [(start[0] + a * along[0] + u * up[0], start[1] + a * along[1] + u * up[1]) for a, u in shape]


def lengthen(
    path: list[Point], extra: int, limits: Bounds, blocked: AbstractSet[Point] = frozenset()
) -> list[Point] | None:
    """The path made longer by exactly so many steps, or None if there is no room for them.

    It gets loops beside its straight parts, that keep within the limits and out of blocked.
    Without room for them, its diagonal parts go around a corner.
    """
    x0, y0, x1, y1 = limits

    # The most steps of a loop that is as high as the limits.
    highest = most = 2 * max(x1 - x0, y1 - y0) + 1
    while extra:
        # An odd number needs one odd loop, and all the others are even.
        index = {point: i for i, point in enumerate(path)}
        # What did not fit before rarely fits now, so it is tried again only at the end.
        most = min(extra, most - (most - extra) % 2)
        for steps in range(most, 0, -2):
            longer = None
            span = loop_span(steps)
            for i in range(len(path) - span):
                (xa, ya), (xb, yb) = path[i], path[i + span]
                if (abs(xb - xa), abs(yb - ya)) not in ((span, 0), (0, span)):
                    continue
                along = ((xb - xa) // span, (yb - ya) // span)
                if any(path[i + j] != (xa + j * along[0], ya + j * along[1]) for j in range(span)):
                    continue
                for up in ((along[1], -along[0]), (-along[1], along[0])):
                    cells = loop(steps, path[i], along, up)
                    if any(p in blocked or not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1) for p in cells):
                        continue
                    # The loop is right in itself. It may touch only the ends of the straight
                    # part, whose cells between them are not there any more.
                    near = {index[q] for p in cells for q in (*around(p), p) if q in index}
                    if near <= set(range(i, i + span + 1)):
                        longer = path[: i + 1] + cells + path[i + span :]
                        break
                if longer:
                    break
            if longer:
                path = longer
                extra -= steps
                most = steps + 1
                break
        else:
            if most < min(extra, highest - 1):
                most = highest
                continue
            bent = _bend(path, extra, limits, blocked)
            if not bent:
                return None
            extra -= len(bent) - len(path)
            path = bent
            most = highest
    return path


def _bend(path: list[Point], extra: int, limits: Bounds, blocked: AbstractSet[Point]) -> list[Point] | None:
    """The path with a diagonal part made longer, by extra steps or by as many as it can be.

    Its first steps go straight, and as many of the last ones, which takes the other way
    around the corner: up to twice as long, and there may be room for loops there.
    """
    x0, y0, x1, y1 = limits
    steps = [(b[0] - a[0], b[1] - a[1]) for a, b in pairwise(path)]
    best: list[Point] | None = None
    for i, (dx, dy) in enumerate(steps):
        if not dx or not dy:
            continue
        length = next((n for n, step in enumerate(steps[i:]) if step != (dx, dy)), len(steps) - i)
        for more in range(min(extra, length - 1), len(best or path) - len(path), -1):
            for first, last in (((dx, 0), (0, dy)), ((0, dy), (dx, 0))):
                cells = [path[i]]
                for step in [first] * more + [(dx, dy)] * (length - more) + [last] * more:
                    cells.append((cells[-1][0] + step[0], cells[-1][1] + step[1]))
                if any(p in blocked or not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1) for p in cells[1:-1]):
                    continue
                bent = path[:i] + cells + path[i + length + 1 :]
                if len(bent) > len(best or path) and not touches_itself(bent):
                    best = bent
    return best
