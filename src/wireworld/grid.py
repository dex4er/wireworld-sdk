"""Sparse grid of WireWorld cells, its simulation and the placement of elements on it."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .element import Variant

type Point = tuple[int, int]

# The smallest and the largest x and y: x0, y0, x1, y1.
type Bounds = tuple[int, int, int, int]

# The numbers are the states of Golly's WireWorld rule.
EMPTY, HEAD, TAIL, CONDUCTOR = range(4)

NEIGHBOURS = [(dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]


class CollisionError(ValueError):
    pass


class Grid(dict[Point, int]):
    """Cells by (x, y), with y growing downwards as in Golly. Empty cells are absent."""

    def run(self, generations: int) -> Grid:
        """The state after so many generations, of all the cells at once."""
        field = Field(self.bounds())
        heads = field.bits(point for point, state in self.items() if state == HEAD)
        tails = field.bits(point for point, state in self.items() if state == TAIL)
        wires = field.bits(self)
        width = field.width
        for _ in range(generations):
            # The heads around each cell are added in binary, first in its row and then in three
            # rows. A head counts itself, which does not matter, as it becomes a tail anyway.
            left, right = heads << 1, heads >> 1
            ones = left ^ heads ^ right
            twos = left & heads | right & (left | heads)
            ones_above, ones_below = ones << width, ones >> width
            twos_above, twos_below = twos << width, twos >> width
            odd = ones ^ ones_above ^ ones_below
            carried = ones & ones_above | ones_below & (ones | ones_above)
            pair = twos | twos_above
            other = twos_below | carried
            pairs = twos & twos_above | twos_below & carried | pair & other
            # One head is odd without a pair, and two are a single pair.
            born = (odd ^ (pair | other)) & ~pairs & wires & ~(heads | tails)
            heads, tails = born, heads
        grid = Grid(dict.fromkeys(self, CONDUCTOR))
        grid.update(dict.fromkeys(field.points(heads), HEAD))
        grid.update(dict.fromkeys(field.points(tails), TAIL))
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

        cells = variant.cells.map(move)
        ports = {move(p.at) for p in variant.ports.values()}
        self._apart(cells, ports)
        self.add(cells, {move(p) for p in variant.reserved}, ports)

    def _apart(self, cells: Mapping[Point, int], ports: set[Point]) -> None:
        # A cell inside an element that touches another element gets its electrons, although no wire joins them. Only the ports may touch.
        shared = cells.keys() & self.cells.keys()
        touching = {
            (x, y)
            for x, y in (cells.keys() & self.beside) - shared
            for dx, dy in NEIGHBOURS
            if (near := (x + dx, y + dy)) in self.cells
            and near not in shared
            and not ((x, y) in ports and near in self._ports)
        }
        if touching:
            raise CollisionError(f'cells touch another element: {sorted(touching)}')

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
