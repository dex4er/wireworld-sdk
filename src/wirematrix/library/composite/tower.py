from collections.abc import Sequence
from dataclasses import dataclass

from wirematrix.circuit import Circuit, Endpoint, Part
from wirematrix.library.basic import Clock
from wirematrix.wire import Wire

from .rom import PLACES, PLANS

# From one pair of columns to the next one below it. A multiple of both periods, so all the pairs get their pulses in the same way.
HIGH = 36
# From the top of a column to the start of the wire that takes its output down, and the distance between two such wires.
OUTPUT = 33
LANE = 3
# The widest column.
WIDTH = 22
# From one output to the next one at the bottom, and the rows in which their wires spread.
SPREAD = 10
FAN = 26


@dataclass(frozen=True)
class Tower:
    """Where the parts are, when the pulse goes down at 0."""

    # The stage of the highest bit. The others are at the left of it.
    last: int
    top: int
    # The columns at both sides, and how they are turned.
    left: tuple[int, str]
    right: tuple[int, str]
    # The output in the middle.
    middle: int
    # Where the pulse is made, from the first stage. With all the stages there is more room for it below them.
    start: tuple[int, int]
    below: tuple[int, int]


TOWERS = {
    4: Tower(27, 41, (-28, 'r0'), (5, 'm0'), -10, (-23, 3), (6, 41)),
    6: Tower(51, 26, (-28, 'm0'), (7, 'r0'), 10, (-24, 0), (2, 32)),
}


def stacked(
    period: int, address: Sequence[str], columns: Sequence[tuple[str, int]], start: int, turns: dict[str, int]
) -> tuple[Circuit, dict[str, Part]]:
    """The memory of a Rom with its columns in pairs one below another, as narrow as a letter.

    The pulse goes down in the middle, between the columns. Their outputs go down at the outer sides, the ones of the highest pair
    outermost, so nothing crosses.
    """
    plan, tower = PLANS[period], TOWERS[period]
    circuit = Circuit(f'TowerFor{period}', period=period)
    first = tower.last - (len(address) - 1) * plan.apart
    x, y = tower.below if 2 ** len(address) == PLACES else tower.start
    pulse = circuit.add(Clock(PLACES * period, first=start * period, pace=period), at=(first + x, y)).Y
    for bit, name in enumerate(address):
        x = first + bit * plan.apart
        stage = circuit.add(plan.late(2**bit), at=(x, 0))
        circuit.add_input(name, at=(x + plan.address[0], plan.address[1]), facing='N') >> stage.B
        pulse >> stage.P
        pulse = stage.Y

    return circuit, pairs(circuit, period, tower, pulse, columns, turns)


def pairs(
    circuit: Circuit,
    period: int,
    tower: Tower,
    pulse: Endpoint,
    columns: Sequence[tuple[str, int]],
    turns: dict[str, int],
) -> dict[str, Part]:
    """The columns in pairs, with the pulse for them, and an output below for each one."""
    plan = PLANS[period]
    half = (len(columns) + 1) // 2
    bottom = tower.top + half * HIGH
    # The number of each column, from the highest pair.
    order = sorted(range(len(columns)), key=lambda number: min(number, len(columns) - 1 - number))
    parts: dict[str, Part] = {}
    # A wire takes the shortest way, so the inner ones come first, and the pulse goes where they have left room for it.
    for number in reversed(order):
        name, bits = columns[number]
        at_left = number < half
        pair = min(number, len(columns) - 1 - number)
        y = tower.top + pair * HIGH
        turned = sum(1 << (place + turns.get(name, 0)) % PLACES for place in range(PLACES) if bits >> place & 1)
        x, orientation = tower.left if at_left else tower.right
        part = parts[name] = circuit.add(plan.column(name, turned), at=(x, y), orientation=orientation)

        away = (half - pair) * LANE
        lane = x - away if at_left else x + WIDTH + away
        down = Wire([(lane, row) for row in range(y + OUTPUT, bottom + 1)])
        wire = circuit.add(down, at=down.at)
        part.Q >> wire.A
        at = (tower.middle + (number - len(columns) // 2) * SPREAD, bottom + FAN)
        wire.Y >> circuit.add_output(name, at=at, facing='S')
    for number in order:
        pulse >> parts[columns[number][0]].C
    return parts
