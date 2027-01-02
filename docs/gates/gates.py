"""The animations of the README, and its list of shapes.

Each animation has one copy of the gate for each combination of its inputs, with a signal every 6 generations on those that are
1. It starts when all the signals have got through, so everything repeats after 6 generations and it goes on without a jump.
"""

from collections.abc import Iterator
from itertools import product

from Pyjo.File import File, curfile

from wirematrix import CONDUCTOR, HEAD, TAIL, Entity, Grid
from wirematrix.element import Port, Variant
from wirematrix.entity import Model
from wirematrix.font import write
from wirematrix.image import to_gif
from wirematrix.library import And, Imply, Nand, Nimply, Nor, Not, Or, Xnor, Xor

GATES: list[type[Model]] = [Not, And, Nand, Or, Nor, Xor, Xnor, Imply, Nimply]
PERIOD = 6
# The wires that are seen, and the whole ones, where the signals of the time before wait.
LEAD = 7
LONG = 90
# Enough rounds for the slowest gate.
START = 10 * PERIOD
# Free cells between two copies.
SPACING = 5
SCALE = 6
# An electron moves on with each fourth picture, or it would be too fast to be followed.
STILL = 4


def place(port: Port, distance: int) -> tuple[int, int]:
    return port.at[0] + distance * port.facing[0], port.at[1] + distance * port.facing[1]


def copy(shape: Variant, values: dict[str, bool], result: bool) -> list[Grid]:
    """The states of one round of the gate, with the values written at the ends of its wires."""
    grid = Grid(shape.cells)
    for port in shape.ports.values():
        grid.update({place(port, distance): CONDUCTOR for distance in range(1, LONG)})
    for name, on in values.items():
        for distance in range(0, LONG - 1, PERIOD) if on else ():
            grid[place(shape.inputs[name], distance)] = HEAD
            grid[place(shape.inputs[name], distance + 1)] = TAIL

    seen = set(shape.cells) | {place(port, i) for port in shape.ports.values() for i in range(1, LEAD + 1)}
    letters = Grid()
    for name, on in (values | {'Y': result}).items():
        port = shape.ports[name]
        # The middle of a digit of 3 x 5 cells, with 2 free cells before it.
        x, y = place(port, LEAD + (4 if port.facing[0] else 5))
        # The digits of two wires side by side would touch.
        if (
            port.facing[0] < 0
            and all(other.facing == port.facing for other in shape.inputs.values())
            and len(values) > 1
        ):
            y += -2 if name == 'A' else 2
        letters.update({(x - 1 + dx, y - 2 + dy): state for (dx, dy), state in write(str(int(on))).items()})

    states: list[Grid] = []
    for generation in range(START, START + PERIOD):
        now = grid.run(generation)
        states.append(Grid({at: now[at] for at in seen} | letters))
    return states


def answers(gate: type[Model]) -> Iterator[tuple[dict[str, bool], bool]]:
    """Each combination of the inputs, with what the gate says to it."""
    entity = Entity(gate)
    for bits in product((False, True), repeat=len(entity.input)):
        values = dict(zip(entity.input, bits, strict=True))
        entity.input.update(values)
        entity.logic()
        yield values, entity.output['Y']


def table(gate: type[Model]) -> str:
    return ''.join(str(int(result)) for _, result in answers(gate))


def frames(gate: type[Model]) -> Iterator[Grid]:
    shape = next(shape for shape in Entity(gate).element.variants if shape.takes(PERIOD))
    copies = [copy(shape, values, result) for values, result in answers(gate)]
    x0, _, x1, _ = copies[0][0].bounds()
    step = x1 - x0 + 1 + SPACING
    for states in zip(*copies, strict=True):
        picture = Grid(
            {(x + number * step, y): s for number, state in enumerate(states) for (x, y), s in state.items()}
        )
        for _ in range(STILL):
            yield picture


def animation(gate: type[Model]) -> bytes:
    return b''.join(to_gif(frames(gate), SCALE))


def file(gate: type[Model]) -> File:
    return curfile().sibling(f'{gate.__name__.lower()}.gif')


def shapes() -> str:
    """All the shapes with their numbers."""
    lines = ['gate    period  clock  delay     size  cells']
    for gate in GATES:
        for shape in Entity(gate).element.variants:
            size = f'{shape.width} x {shape.height}'
            clock = 'yes' if shape.clocked else 'no'
            period, delay = str(shape.period), shape.delay['Y']
            lines.append(f'{gate.__name__:6}  {period:>6}  {clock:>5}  {delay:5}  {size:>7}  {len(shape.cells):5}')
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    for gate in GATES:
        file(gate).spew(animation(gate))
    print(shapes(), end='')
