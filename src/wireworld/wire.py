"""Wires: the first element whose class makes its shape, in place of a YAML diagram."""

from __future__ import annotations

from collections.abc import Iterable
from heapq import heappop, heappush
from itertools import count

from .element import DIRECTIONS, Element, Port, Variant
from .grid import CONDUCTOR, HEAD, NEIGHBOURS, TAIL, Grid, Layout, Point

# A head, its tail and the recovering cell: signals cannot follow closer than that.
WIRE_PERIOD = 3


class RouteError(ValueError):
    pass


def around(point: Point) -> set[Point]:
    return {(point[0] + dx, point[1] + dy) for dx, dy in NEIGHBOURS}


class Wire:
    """A wire along the cells of a path, from A to Y.

    Electrons are numbers of steps from A, at least 1: the tail is one step behind the head.
    """

    A: bool
    Y: bool

    def __init__(self, path: list[Point], electrons: Iterable[int] = ()) -> None:
        for i, point in enumerate(path):
            touching = [j for j, other in enumerate(path) if other in around(point) or other == point]
            if touching != [j for j in (i - 1, i, i + 1) if 0 <= j < len(path)]:
                raise RouteError(f"the wire is broken or touches itself at {point}")
        self.path = path
        self.electrons = tuple(electrons)
        for step in self.electrons:
            if not 1 <= step < len(path):
                raise ValueError(f"no step {step} on a wire of {len(path) - 1} steps")
        # Where the top left corner of the element is, in the coordinates of the path.
        self.at = (min(x for x, _ in path) - 1, min(y for _, y in path) - 1)

    @property
    def element(self) -> Element:
        cells = [(x - self.at[0], y - self.at[1]) for x, y in self.path]
        # The ends belong to the elements that the wire joins, with cells of theirs around.
        ends = around(cells[0]) | around(cells[-1])
        reserved = {p for cell in cells for p in around(cell)} - ends - set(cells)

        states = Grid(dict.fromkeys(cells, CONDUCTOR))
        for step in self.electrons:
            states[cells[step]] = HEAD
            states[cells[step - 1]] = TAIL

        def outwards(end: Point, inner: Point, default: str) -> Point:
            dx, dy = end[0] - inner[0], end[1] - inner[1]
            return (dx, 0) if dx else (0, dy) if dy else DIRECTIONS[default]

        variant = Variant(
            width=max(x for x, _ in cells) + 2,
            height=max(y for _, y in cells) + 2,
            cells=states,
            reserved=frozenset(reserved),
            inputs={"A": Port("A", cells[0], outwards(cells[0], cells[min(1, len(cells) - 1)], "W"))},
            outputs={"Y": Port("Y", cells[-1], outwards(cells[-1], cells[max(-2, -len(cells))], "E"))},
            delay={"Y": len(cells) - 1},
            period=WIRE_PERIOD,
        )
        return Element("Wire", [variant])

    def logic(self) -> None:
        self.Y = self.A


def route(layout: Layout, start: Point, end: Point) -> list[Point]:
    """The path of the fastest wire from start to end, with the fewest turns.

    A signal moves to any of the 8 neighbours in one generation, so diagonals are as good as
    straight lines. A shortest path never touches itself, as that would be a shortcut.
    """
    x0, y0, x1, y1 = layout.bounds()
    # Any wire of the layout next to the new one would take its signals.
    blocked = layout.reserved | layout.cells.keys()
    for cell in layout.cells.keys() - {start, end}:
        blocked |= around(cell)
    blocked -= {start, end}

    # A state is a cell and the direction the wire came from, as turns depend on it.
    type State = tuple[Point, Point | None]
    order = count()
    first: State = (start, None)
    queue = [(0, 0, next(order), first)]
    best = {first: (0, 0)}
    previous: dict[State, State] = {}
    while queue:
        steps, turns, _, state = heappop(queue)
        point, heading = state
        if point == end:
            path = [point]
            while state in previous:
                state = previous[state]
                path.append(state[0])
            return path[::-1]
        if (steps, turns) > best[state]:
            continue
        for step in NEIGHBOURS:
            after = (point[0] + step[0], point[1] + step[1])
            if after in blocked or not (x0 <= after[0] <= x1 and y0 <= after[1] <= y1):
                continue
            cost = (steps + 1, turns + (heading not in (None, step)))
            new: State = (after, step)
            if new not in best or cost < best[new]:
                best[new] = cost
                previous[new] = state
                heappush(queue, (*cost, next(order), new))
    raise RouteError(f"no way from {start} to {end}")
