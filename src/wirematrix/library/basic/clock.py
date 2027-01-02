from dataclasses import replace

from wirematrix.element import DIRECTIONS, Element, Output, Period, Port, Variant
from wirematrix.grid import CONDUCTOR, HEAD, TAIL, Grid, Point
from wirematrix.hardware import Hardware
from wirematrix.wire import WIRE_PERIOD, around

from .memory import Memory


class Clock:
    """A signal on Y every so many generations. The first one is there in the generation given as first.

    The clock gives a digital circuit its rhythm. Signals take different time to go through different gates, and the
    clock tells when all of them are ready and the next step can begin. Real ones have a crystal of quartz that
    vibrates.

    In WireWorld it is the simplest thing that lives: a loop of wire with an electron that goes around for ever. It
    passes the same place once in as many generations as the loop has cells, and each time a copy of it leaves on Y.

    A loop of 3 or 5 cells is not possible: its cells would touch across, and the electron would take a shortcut. So
    for these periods the loop is twice as long and has two electrons.

    Most clocks tick much more slowly than the signals in the circuit follow each other: a counter that people can read changes every
    768 generations, and what shows its number works with a signal every 6. Clock(768, pace=6) is for that. It
    tells that its ticks belong to signals 6 generations apart, so the gates around it are the ones for 6. Its loop is folded in rows, as
    a ring of 768 cells would take more room than the rest. It is the loop of a Memory with a single 1 among many 0.
    """

    Y: Output

    figure = 'hourglass'

    def __init__(self, period: int, first: int = 0, pace: int | None = None) -> None:
        self.memory: Memory | None = None
        # How many generations a tick takes, which its shape does not tell when there is a pace.
        self.ticks = period
        if period < WIRE_PERIOD:
            raise ValueError(f'a clock takes at least {WIRE_PERIOD} generations, not {period}')
        if not 0 <= first < period:
            raise ValueError(f'the first signal comes in a generation from 0 to {period - 1}, not {first}')
        if pace is not None:
            if pace < WIRE_PERIOD or period % pace or first % pace:
                raise ValueError(
                    f'the ticks have to be at multiples of the pace, {period} and {first} are not ones of {pace}'
                )
            self.memory = Memory(1 << first // pace, period // pace, pace)
            shape = self.memory.element.variants[0]
            output = replace(shape.outputs['Q'], name='Y')
            self.element = Element('Clock', [replace(shape, outputs={'Y': output}, delay={'Y': shape.delay['Q']})])
            return
        cells = ring(2 * period if period in (3, 5) else period)
        width = max(x for x, _ in cells) + 1
        # Beside the first cell of the ring only.
        output = (width, 0)
        states = Grid(dict.fromkeys([*cells, output], CONDUCTOR))
        for head in range((1 - first) % period, len(cells), period):
            states[cells[head]] = HEAD
            states[cells[head - 1]] = TAIL
        if first == 0:
            states[output] = HEAD
        reserved = {(x, y) for cell in states for x, y in around(cell) if x <= width} - states.keys()

        def move(point: Point) -> Point:
            return (point[0] + 1, point[1] + 1)

        variant = Variant(
            width=width + 2,
            height=max(y for _, y in cells) + 3,
            cells=states.map(move),
            reserved=frozenset(map(move, reserved)),
            inputs={},
            outputs={'Y': Port('Y', move(output), DIRECTIONS['E'])},
            delay={'Y': first},
            period=Period(period, period),
            clocked=True,
        )
        self.element = Element('Clock', [variant])

    @property
    def verilog(self) -> Hardware:
        if not self.memory:
            return Hardware("assign Y = 1'b1;")
        ring = self.memory.verilog
        return Hardware(ring.body.replace('assign Q', 'assign Y'), ring.parameters)

    def logic(self) -> None:
        if self.memory:
            self.memory.logic()
        self.Y = self.memory.Q if self.memory else True


def ring(length: int) -> list[Point]:
    """The cells of a loop in the order of the signal, clockwise from the top of the right side.

    It is a rectangle without its corners, which has an even number of cells. One corner is cut deeper when the number
    is odd.
    """
    sides = (length + 1) // 2 + 4
    height = sides // 2
    width = sides - height
    right = [(width - 1, y) for y in range(1, height - 1)]
    bottom = [(x, height - 1) for x in range(width - 2, 0, -1)]
    left = [(0, y) for y in range(height - 2, 0, -1)]
    top = [(x, 0) for x in range(1, width - 1)]
    if length % 2:
        return right + bottom[:-1] + [(1, height - 2)] + left[1:] + top
    return right + bottom + left + top
