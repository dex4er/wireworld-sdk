from itertools import count
from math import isqrt

from wirematrix.grid import Point
from wirematrix.wire import Wire, loop, loop_span


class Delay(Wire):
    """A signal comes out on Y so many generations after it came on A. Delay(20) takes 20 generations.

    Signals work together only when they meet, and one that has a shorter way has to wait for the other. A delay also
    keeps a signal for later: what is on its way inside is remembered, and early computers had their memory in such
    delay lines, of mercury.

    A signal in WireWorld moves by one cell in each generation, always, so the only way to delay it is a longer wire.
    Here it is folded into a small rectangle, with A on its left side and Y on the right. The folds keep a free cell
    between them, as a signal would jump over otherwise.
    """

    # It is there to be seen, so it is not only a wire in a diagram.
    passes: dict[str, str] = {}
    figure = 'delay'

    def __init__(self, generations: int) -> None:
        if generations < 1:
            raise ValueError(f'a delay takes at least 1 generation, not {generations}')
        # Wires take at most half of the cells, so a smaller square cannot be enough.
        widths = count(max(2, isqrt(2 * generations) - 2))
        super().__init__(next(filter(None, (fold(generations, width) for width in widths))))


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
