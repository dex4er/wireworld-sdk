from itertools import count
from math import isqrt

from wireworld.grid import Point
from wireworld.wire import Wire, loop, loop_span


class Delay(Wire):
    """A wire folded into a small rectangle, with A on its left side and Y on the right.

    Its class makes the shape, so it has no YAML file: Delay(20) takes 20 generations.
    """

    def __init__(self, generations: int) -> None:
        if generations < 1:
            raise ValueError(f"a delay takes at least 1 generation, not {generations}")
        # Wires take at most half of the cells, so a smaller square cannot be enough.
        for width in count(max(2, isqrt(2 * generations) - 2)):
            path = fold(generations, width)
            if path:
                break
        super().__init__(path)


def fold(generations: int, width: int) -> list[Point] | None:
    """A path as wide as width and no higher, or None if it would be too short."""
    path = [(0, 0)]
    extra = generations - (width - 1)
    while extra > 0:
        # As high as the width allows; the first loop takes the odd step, if there is one.
        steps = min(extra, 2 * (width - 5) + extra % 2)
        end = path[-1][0] + loop_span(steps)
        if steps < 1 or end > width - 1:
            return None
        path += [*loop(steps, path[-1]), (end, 0)]
        extra -= steps
    return path + [(x, 0) for x in range(path[-1][0] + 1, width)]
