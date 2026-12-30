"""Places for the pins of a circuit that were given none."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from itertools import islice, permutations, product

from .grid import Point
from .wire import Bounds

# Tried in turn: how far a pin is beside a port that faces its way along the edge, how far
# the pins are from each other, and from the elements. The last one leaves straight parts of
# wires for the loops that make them longer.
SETTINGS = ((5, 5, 12), (8, 9, 18), (14, 14, 28))
# Orders of the pins tried with each of the settings.
ORDERS = 24


@dataclass(frozen=True)
class Loose:
    """A pin to place, with the port that it connects to, unless that is a pin too."""

    name: str
    facing: Point
    port: Point | None
    port_facing: Point


def placements(
    loose: list[Loose], fixed: list[tuple[Point, Point]], elements: Bounds
) -> Iterator[dict[str, Point]]:
    """Places for the pins, the most promising first. Fixed pins are places with facings."""
    sides = {facing: [p for p in loose if p.facing == facing] for facing in {p.facing for p in loose}}
    for gap, spacing, margin in SETTINGS:
        ranked = {side: _rank(pins, elements, gap) for side, pins in sides.items()}
        orders = product(*(_orders(len(pins)) for pins in ranked.values()))
        for chosen in islice(orders, ORDERS):
            along: dict[Point, list[tuple[str, int]]] = {}
            for (side, pins), order in zip(ranked.items(), chosen):
                axis = 1 if side[0] else 0
                taken = [at[axis] for at, facing in fixed if facing == side]
                spots = _spread([wanted for _, wanted in pins], taken, spacing)
                along[side] = [(pins[i][0], spot) for i, spot in zip(order, spots)]
            yield _on_edges(along, fixed, elements, margin)


def _rank(pins: list[Loose], elements: Bounds, gap: int) -> list[tuple[str, int]]:
    """The pins of a side in the order of the places they want along it."""
    x0, y0, x1, y1 = elements
    ranked = []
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
    back = sum(spot - want for spot, want in zip(spots, wanted)) // len(wanted)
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
