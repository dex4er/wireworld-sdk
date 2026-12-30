"""Places for the elements and the pins of a circuit that were given none."""

from __future__ import annotations

from collections.abc import Iterator
from collections.abc import Set as AbstractSet
from dataclasses import dataclass, field
from itertools import count, islice, permutations, product

from .grid import Grid, Point
from .wire import Bounds

# Tried in turn: how far a pin is beside a port that faces its way along the edge, how far
# the pins are from each other, and from the elements. The last one leaves straight parts of
# wires for the loops that make them longer.
SETTINGS = ((5, 5, 12), (8, 9, 18), (14, 14, 28))
# Orders of the pins tried with each of the settings.
ORDERS = 24


# Tried in turn for elements: the distances between columns and between the ones in a column.
# The wires of pins and the loops of wires have to fit there.
DISTANCES = ((14, 14), (20, 22), (32, 34))


@dataclass
class Feed:
    """An input of an element, with the output of another one that drives it."""

    source: Block
    output: Point
    input: Point
    facing: Point


@dataclass(eq=False)
class Block:
    """An element to place, or one that has its place already."""

    name: str
    width: int
    height: int
    at: Point | None
    feeds: list[Feed] = field(default_factory=list[Feed])


def arrange(blocks: list[Block]) -> Iterator[dict[str, Point]]:
    """Places for the blocks without one, in columns from the inputs to the outputs.

    The blocks are in an order in which each one comes after those that feed it.
    """
    depth: dict[Block, int] = {}
    fed: dict[Block, list[Feed]] = {block: [] for block in blocks}
    for block in blocks:
        depth[block] = max((depth[feed.source] + 1 for feed in block.feeds), default=0)
        for feed in block.feeds:
            fed[feed.source].append(Feed(block, feed.output, feed.input, feed.facing))

    # From the top to the bottom as the inputs that they lead to, so that wires do not cross.
    rank: dict[Block, int] = {}

    def visit(block: Block) -> None:
        if block not in rank:
            for feed in sorted(block.feeds, key=lambda f: (f.facing[1], f.input[1])):
                visit(feed.source)
            rank[block] = len(rank)

    for block in blocks:
        if not fed[block]:
            visit(block)

    for across, down in DISTANCES:
        places = {block: block.at for block in blocks if block.at is not None}
        left = min((x for x, _ in places.values()), default=0)
        for block in sorted(blocks, key=lambda b: (depth[b], rank[b])):
            if block in places:
                continue
            followers = [feed for feed in fed[block] if feed.source in places]
            # The first column grows one way only, and the others stay near what feeds them.
            ways = (1, -1) if block.feeds else (1,)
            if block.feeds:
                x = across + max(places[f.source][0] + f.source.width for f in block.feeds)
                rows = [
                    places[f.source][1] + f.output[1] - f.input[1] - f.facing[1] * SETTINGS[0][0] for f in block.feeds
                ]
            elif followers:
                x = min(places[f.source][0] for f in followers) - across - block.width
                rows = [
                    places[f.source][1] + f.input[1] + f.facing[1] * SETTINGS[0][0] - f.output[1] for f in followers
                ]
            else:
                # Below those that come before it in its column, or above those that come after.
                column = [other for other in places if depth[other] == depth[block]]
                before = [other for other in column if rank[other] < rank[block]]
                after = [other for other in column if rank[other] > rank[block]]
                x, rows = left, [0]
                if before:
                    x = min(places[other][0] for other in before)
                    rows = [max(places[other][1] + other.height for other in before) + down]
                elif after:
                    x = min(places[other][0] for other in after)
                    rows = [min(places[other][1] for other in after) - down - block.height]
                    ways = (-1,)
            y = sum(rows) // len(rows)

            steps = ((x, y + i * way) for i in count() for way in ways)
            places[block] = next(at for at in steps if _is_free(block, at, places, across, down))
        yield {block.name: place for block, place in places.items()}


def _is_free(block: Block, at: Point, places: dict[Block, Point], across: int, down: int) -> bool:
    x, y = at
    return all(
        x + block.width + across // 2 <= ox
        or ox + other.width + across // 2 <= x
        or y + block.height + down <= oy
        or oy + other.height + down <= y
        for other, (ox, oy) in places.items()
    )


@dataclass(frozen=True)
class Loose:
    """A pin to place, with the port that it connects to, unless that is a pin too."""

    name: str
    facing: Point
    port: Point | None
    port_facing: Point


def placements(
    loose: list[Loose], fixed: list[tuple[Point, Point]], elements: Bounds, most: int = ORDERS
) -> Iterator[dict[str, Point]]:
    """Places for the pins, the most promising first. Fixed pins are places with facings."""
    sides = {facing: [p for p in loose if p.facing == facing] for facing in {p.facing for p in loose}}
    for gap, spacing, margin in SETTINGS:
        ranked = {side: _rank(pins, elements, gap) for side, pins in sides.items()}
        orders = product(*(_orders(len(pins)) for pins in ranked.values()))
        for chosen in islice(orders, most):
            along: dict[Point, list[tuple[str, int]]] = {}
            for (side, pins), order in zip(ranked.items(), chosen, strict=True):
                axis = 1 if side[0] else 0
                taken = [at[axis] for at, facing in fixed if facing == side]
                spots = _spread([wanted for _, wanted in pins], taken, spacing)
                along[side] = [(pins[i][0], spot) for i, spot in zip(order, spots, strict=True)]
            yield _on_edges(along, fixed, elements, margin)


def beside(cells: Grid, target: Bounds, limits: Bounds, blocked: AbstractSet[Point]) -> Point | None:
    """The place nearest to the target for cells with their corner at (0, 0), or None."""
    _, _, right, bottom = cells.bounds()
    x0, y0, x1, y1 = target

    def distance(at: Point) -> tuple[int, int]:
        dx, dy = max(x0 - at[0] - right, at[0] - x1, 0), max(y0 - at[1] - bottom, at[1] - y1, 0)
        off = (2 * at[0] + right - x0 - x1, 2 * at[1] + bottom - y0 - y1)
        return (dx * dx + dy * dy, off[0] * off[0] + off[1] * off[1])

    places = product(range(limits[0], limits[2] - right + 1), range(limits[1], limits[3] - bottom + 1))
    # Nothing goes through the text, so all of its rectangle has to be free.
    area = list(product(range(right + 1), range(bottom + 1)))
    for x, y in sorted(places, key=distance):
        if not any((x + dx, y + dy) in blocked for dx, dy in area):
            return (x, y)
    return None


def _rank(pins: list[Loose], elements: Bounds, gap: int) -> list[tuple[str, int]]:
    """The pins of a side in the order of the places they want along it."""
    x0, y0, x1, y1 = elements
    ranked: list[tuple[int, int, str]] = []
    for pin in pins:
        axis = 1 if pin.facing[0] else 0
        if pin.port is None:
            ranked.append((((y0 + y1) // 2 if axis else (x0 + x1) // 2), 0, pin.name))
            continue
        turn = pin.port_facing[axis]
        # Of the ports that face along the edge, a farther one is reached around a nearer one.
        edge = {(-1, 0): x0, (1, 0): x1, (0, -1): y0, (0, 1): y1}[pin.facing]
        distance = abs(pin.port[1 - axis] - edge)
        ranked.append((pin.port[axis] + turn * gap, turn * distance, pin.name))
    return [(name, wanted) for wanted, _, name in sorted(ranked, key=lambda r: r[:2])]


def _orders(count: int) -> list[tuple[int, ...]]:
    """Orders of so many pins, the ones closest to the first one before the others."""
    first = tuple(range(count))
    if count <= 5:
        orders = list(permutations(first))
    else:
        orders = [first]
        for i, j in product(range(count), repeat=2):
            rest = [*first[:i], *first[i + 1 :]]
            orders.append((*rest[:j], i, *rest[j:]))
        orders = list(dict.fromkeys(orders))
    return sorted(orders, key=lambda o: sum(abs(i - place) for place, i in enumerate(o)))


def _spread(wanted: list[int], taken: list[int], spacing: int) -> list[int]:
    """Places as near as possible to the wanted ones, which are sorted, but not too close."""

    def clear(spots: list[int]) -> bool:
        return all(abs(spot - other) >= spacing for spot in spots for other in taken)

    spots: list[int] = []
    for want in wanted:
        spot = max(want, spots[-1] + spacing) if spots else want
        while not clear([spot]):
            spot += 1
        spots.append(spot)
    # Pushed only forwards until now, so move them back by the half of it.
    back = sum(spot - want for spot, want in zip(spots, wanted, strict=True)) // len(wanted)
    centred = [spot - back for spot in spots]
    return centred if clear(centred) else spots


def _on_edges(
    along: dict[Point, list[tuple[str, int]]],
    fixed: list[tuple[Point, Point]],
    elements: Bounds,
    margin: int,
) -> dict[str, Point]:
    """Each side goes beyond the elements and beyond the pins of the sides next to it."""
    x0, y0, x1, y1 = elements
    xs = [spot for (dx, _), pins in along.items() if not dx for _, spot in pins]
    ys = [spot for (dx, _), pins in along.items() if dx for _, spot in pins]
    xs += [at[0] for at, facing in fixed if not facing[0]]
    ys += [at[1] for at, facing in fixed if facing[0]]
    edges = {
        (-1, 0): min([x0 - margin, *(x - 2 for x in xs)]),
        (1, 0): max([x1 + margin, *(x + 2 for x in xs)]),
        (0, -1): min([y0 - margin, *(y - 2 for y in ys)]),
        (0, 1): max([y1 + margin, *(y + 2 for y in ys)]),
    }
    for at, facing in fixed:
        edges[facing] = at[0] if facing[0] else at[1]
    return {
        name: (edges[side], spot) if side[0] else (spot, edges[side])
        for side, pins in along.items()
        for name, spot in pins
    }
