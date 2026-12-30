"""Sparse grid of WireWorld cells, its simulation and the placement of elements on it."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .element import Variant

type Point = tuple[int, int]

# The numbers are the states of Golly's WireWorld rule.
EMPTY, HEAD, TAIL, CONDUCTOR = range(4)

NEIGHBOURS = [(dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]


class CollisionError(ValueError):
    pass


class Grid(dict[Point, int]):
    """Cells by (x, y), with y growing downwards as in Golly. Empty cells are absent."""

    def run(self, generations: int) -> Grid:
        """The state after so many generations. Only the electrons take time, not the wires."""
        grid = Grid(self)
        heads = [point for point, state in grid.items() if state == HEAD]
        tails = [point for point, state in grid.items() if state == TAIL]
        for _ in range(generations):
            counts = Counter((x + dx, y + dy) for x, y in heads for dx, dy in NEIGHBOURS)
            born = [p for p, n in counts.items() if n <= 2 and grid.get(p) == CONDUCTOR]
            grid.update(dict.fromkeys(tails, CONDUCTOR))
            grid.update(dict.fromkeys(heads, TAIL))
            grid.update(dict.fromkeys(born, HEAD))
            heads, tails = born, heads
        return grid

    def map(self, transform: Callable[[Point], Point]) -> Grid:
        return Grid({transform(point): state for point, state in self.items()})

    def bounds(self) -> tuple[int, int, int, int]:
        """(min x, min y, max x, max y)"""
        if not self:
            return (0, 0, 0, 0)
        xs = [x for x, _ in self]
        ys = [y for _, y in self]
        return (min(xs), min(ys), max(xs), max(ys))

    def normalized(self) -> Grid:
        x0, y0, _, _ = self.bounds()
        return self.map(lambda p: (p[0] - x0, p[1] - y0))

    def __str__(self) -> str:
        x0, y0, x1, y1 = self.bounds()
        return '\n'.join(''.join('.@*#'[self.get((x, y), EMPTY)] for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1))


class Layout:
    """Elements placed on a common grid, with the reserved cells ("+") enforced."""

    def __init__(self) -> None:
        self.cells = Grid()
        self.reserved: set[Point] = set()
        # The cells next to a conductor, kept as finding them again for each wire is slow.
        self.beside: set[Point] = set()
        self._ports: set[Point] = set()

    def copy(self) -> Layout:
        layout = Layout()
        layout.cells = Grid(self.cells)
        layout.reserved = self.reserved.copy()
        layout.beside = self.beside.copy()
        layout._ports = self._ports.copy()
        return layout

    def place(self, variant: Variant, x: int = 0, y: int = 0) -> None:
        def move(point: Point) -> Point:
            return (point[0] + x, point[1] + y)

        self.add(
            variant.cells.map(move),
            {move(p) for p in variant.reserved},
            {move(p.at) for p in variant.ports.values()},
        )

    def add(self, cells: Mapping[Point, int], reserved: set[Point], ports: set[Point]) -> None:
        # Two elements may share a cell only where both have a port: that is how they connect.
        clashes = (
            (cells.keys() & self.reserved)
            | (reserved & self.cells.keys())
            | ((cells.keys() & self.cells.keys()) - (ports & self._ports))
        )
        if clashes:
            raise CollisionError(f'cells already taken or reserved: {sorted(clashes)}')
        # At a shared port the electron stays, whichever of the two brought it.
        for point, state in cells.items():
            if state != CONDUCTOR or point not in self.cells:
                self.cells[point] = state
        self.beside.update((x + dx, y + dy) for x, y in cells for dx, dy in NEIGHBOURS)
        self.reserved |= reserved
        self._ports |= ports

    def bounds(self) -> tuple[int, int, int, int]:
        return Grid(dict.fromkeys(self.cells.keys() | self.reserved, EMPTY)).bounds()
