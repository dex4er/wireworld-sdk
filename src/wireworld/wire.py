"""Wires: the first element whose class makes its shape, in place of a YAML diagram."""

from __future__ import annotations

from collections.abc import Iterable
from collections.abc import Set as AbstractSet

from .element import DIRECTIONS, Element, Port, Variant
from .grid import CONDUCTOR, HEAD, NEIGHBOURS, TAIL, Grid, Layout, Point

# A head, its tail and the recovering cell: signals cannot follow closer than that.
WIRE_PERIOD = 3


# The smallest and the largest x and y: x0, y0, x1, y1.
type Bounds = tuple[int, int, int, int]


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
        {index[p] for p in around(point) if p in index}
        != {j for j in (i - 1, i + 1) if 0 <= j < len(path)}
        for point, i in index.items()
    )


class Wire:
    """A wire along the cells of a path, from A to Y.

    Electrons are numbers of steps from A, at least 1: the tail is one step behind the head.
    """

    A: bool
    Y: bool

    def __init__(self, path: list[Point], electrons: Iterable[int] = ()) -> None:
        if touches_itself(path):
            raise RouteError("the wire is broken or touches itself")
        self.path = path
        self.electrons = tuple(electrons)
        for step in self.electrons:
            if not 1 <= step < len(path):
                raise ValueError(f"no step {step} on a wire of {len(path) - 1} steps")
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
            inputs={"A": Port("A", cells[0], outwards(cells[0], cells[min(1, len(cells) - 1)], "W"))},
            outputs={"Y": Port("Y", cells[-1], outwards(cells[-1], cells[max(-2, -len(cells))], "E"))},
            delay={"Y": len(cells) - 1},
            period=WIRE_PERIOD,
        )
        return Element(type(self).__name__, [variant])

    def logic(self) -> None:
        self.Y = self.A


def obstacles(layout: Layout, start: Point, end: Point) -> set[Point]:
    """The cells that a wire from start to end cannot take."""
    # Any conductor of the layout next to the wire would take its signals.
    blocked = layout.reserved | layout.cells.keys()
    for cell in layout.cells.keys() - {start, end}:
        blocked |= around(cell)
    return blocked - {start, end}


def route(
    layout: Layout, start: Point, end: Point, limits: Bounds | None = None
) -> list[Point]:
    """The path of the fastest wire from start to end, with the fewest turns.

    A signal moves to any of the 8 neighbours in one generation, so diagonals are as good as
    straight lines. A shortest path never touches itself, as that would be a shortcut. It stays
    within the limits, which are the bounds of the layout by default.
    """
    x0, y0, x1, y1 = limits or layout.bounds()
    blocked = obstacles(layout, start, end)

    # The steps to the end from all cells that are not farther from it than the start.
    steps = {end: 0}
    front = [end]
    while front and start not in steps:
        reached = []
        for x, y in front:
            for dx, dy in NEIGHBOURS:
                point = (x + dx, y + dy)
                if point in steps or point in blocked:
                    continue
                if x0 <= point[0] <= x1 and y0 <= point[1] <= y1:
                    steps[point] = steps[x, y] + 1
                    reached.append(point)
        front = reached
    if start not in steps:
        raise RouteError(f"no way from {start} to {end}")

    # All the shortest paths step by step: for each cell and the direction the wire came from,
    # the turns until there and the path back, as nested pairs.
    type Back = tuple[Point, Back | None]
    ways: dict[tuple[Point, Point | None], tuple[int, Back]] = {(start, None): (0, (start, None))}
    for left in range(steps[start] - 1, -1, -1):
        further: dict[tuple[Point, Point | None], tuple[int, Back]] = {}
        for (point, heading), (turns, back) in ways.items():
            for step in NEIGHBOURS:
                after = (point[0] + step[0], point[1] + step[1])
                if steps.get(after) != left:
                    continue
                count = turns + (heading not in (None, step))
                if (after, step) not in further or count < further[after, step][0]:
                    further[after, step] = (count, (after, back))
        ways = further
    back: Back | None = min(ways.values(), key=lambda way: way[0])[1]
    path = []
    while back:
        path.append(back[0])
        back = back[1]
    return path[::-1]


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
    return [
        (start[0] + a * along[0] + u * up[0], start[1] + a * along[1] + u * up[1])
        for a, u in shape
    ]


def lengthen(
    path: list[Point], extra: int, limits: Bounds, blocked: AbstractSet[Point] = frozenset()
) -> list[Point] | None:
    """The path made longer by exactly so many steps, or None if there is no room for them.

    It gets loops beside its straight parts, that keep within the limits and out of blocked.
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
                if any(
                    path[i + j] != (xa + j * along[0], ya + j * along[1]) for j in range(span)
                ):
                    continue
                for up in ((along[1], -along[0]), (-along[1], along[0])):
                    cells = loop(steps, path[i], along, up)
                    if any(
                        p in blocked or not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1) for p in cells
                    ):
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
            if most >= min(extra, highest - 1):
                return None
            most = highest
    return path
