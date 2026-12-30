"""Test bench: an element run as WireWorld against its logic()."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from itertools import product
from typing import TYPE_CHECKING

from .element import Variant
from .entity import Entity
from .golly import bgolly_engine
from .grid import CONDUCTOR, HEAD, TAIL, Grid, Point

if TYPE_CHECKING:
    from .circuit import Circuit

type Engine = Callable[[Grid, int], Grid]
type Inputs = dict[str, bool]
type Outputs = dict[str, bool]
type Logic = Callable[[Inputs], Outputs]

# Slots checked for an element without inputs, such as a clock.
FREE_SLOTS = 8
# Generations after the last signal in which an echo or an oscillation has to show up.
SETTLE = 24
# The electron of a wire and the cell behind it: signals cannot be closer than that.
MIN_PERIOD = 3
MAX_PERIOD = 24
# Signals farther apart than the period have to work too.
SPARE_PERIODS = 4

ENGINES: dict[str, Engine] = {"python": Grid.run, "bgolly": bgolly_engine}


class VerifyError(AssertionError):
    pass


@dataclass
class Bench:
    """What a run has shown: when each output fired, and electrons sent back to the inputs."""

    fired: dict[str, list[int]]
    echoes: dict[str, int] = field(default_factory=dict)


def bench(variant: Variant, slots: list[Inputs], period: int, time: int, engine: Engine) -> Bench:
    """Run the signals of slots, one slot each period, and read the outputs up to time.

    Everything is in the picture from the start: the electrons of the later slots wait on
    long wires of the inputs, and the ones that left are still on the wires of the outputs
    at the end. So a single run of any engine is enough, without a look at each generation.
    """
    length = time + 2
    grid = Grid(variant.cells)

    def lead(port: str) -> list[Point]:
        (x, y), (dx, dy) = variant.ports[port].at, variant.ports[port].facing
        return [(x + i * dx, y + i * dy) for i in range(length + 1)]

    for port in variant.ports:
        wire = lead(port)[1:]
        if grid.keys() & set(wire):
            raise VerifyError(f"the wire of port {port} runs into the element")
        grid.update(dict.fromkeys(wire, CONDUCTOR))
    for number, slot in enumerate(slots):
        for name, value in slot.items():
            if value:
                wire = lead(name)
                grid[wire[number * period]] = HEAD
                grid[wire[number * period + 1]] = TAIL
    grid = engine(grid, time)
    # A head i cells away from the port was on it i generations ago.
    fired = {
        name: sorted(time - i for i, p in enumerate(lead(name)) if i <= time and grid[p] == HEAD)
        for name in variant.outputs
    }
    echoes = {name: sum(grid[p] == HEAD for p in lead(name)[1:]) for name in variant.inputs}
    return Bench(fired, {name: count for name, count in echoes.items() if count})


def combinations(variant: Variant) -> list[Inputs]:
    names = list(variant.inputs)
    return [dict(zip(names, bits)) for bits in product((False, True), repeat=len(names))]


def stimulus(variant: Variant) -> list[Inputs]:
    """Slots in which each combination of the inputs is followed by each other one."""
    if not variant.inputs:
        return [{}] * FREE_SLOTS
    every = combinations(variant)
    slots = [every[0]]
    # An Eulerian circuit over all ordered pairs, found greedily: the highest unused first.
    unused = {i: list(range(len(every))) for i in range(len(every))}
    current = 0
    while unused[current]:
        current = unused[current].pop()
        slots.append(every[current])
    return slots


def verify(variant: Variant, logic: Logic, period: int, engine: Engine = Grid.run) -> None:
    """Raise VerifyError unless the outputs fire exactly when logic() and delay say."""
    slots = stimulus(variant)
    latest = max(variant.delay.values(), default=0)
    time = (len(slots) - 1) * period + latest + (SETTLE if variant.inputs else 0)
    values = [logic(slot) for slot in slots]
    result = bench(variant, slots, period, time, engine)
    for name, delay in variant.delay.items():
        expected = [n * period + delay for n, out in enumerate(values) if out[name]]
        if result.fired[name] != expected:
            wrong = min(set(expected) ^ set(result.fired[name]))
            kind = "missing" if wrong in expected else "unexpected"
            raise VerifyError(
                f"output {name}, period {period}: {kind} signal in generation {wrong} "
                f"(slot {(wrong - delay) // period})"
            )
    if result.echoes:
        raise VerifyError(f"period {period}: electrons sent back to inputs {result.echoes}")


def check_entity(
    make: Callable[[], Entity | Circuit], variant: int = 0, engine: Engine = Grid.run
) -> None:
    """Verify an element or a circuit with its period and with a few longer ones.

    It is made anew for each period, so that no state is left from the one before.
    """
    period = make().element.variants[variant].period
    if period is None:
        raise VerifyError("no period in the definition")
    for longer in range(SPARE_PERIODS):
        entity = make()

        def logic(inputs: Inputs, entity: Entity | Circuit = entity) -> Outputs:
            entity.input.update(inputs)
            entity.logic()
            return dict(entity.output)

        verify(entity.element.variants[variant], logic, period + longer, engine)


@dataclass
class Probe:
    """Timing and truth table of a combinational element, taken from its simulation."""

    delay: dict[str, int]
    table: list[tuple[Inputs, Outputs]]
    period: int


def probe(variant: Variant, engine: Engine = Grid.run) -> Probe:
    time = 4 * (variant.width + variant.height) + SETTLE
    delay: dict[str, int] = {}
    table = []
    for inputs in combinations(variant):
        result = bench(variant, [inputs], MIN_PERIOD, time, engine)
        on = [name for name, value in inputs.items() if value]
        if result.echoes:
            raise VerifyError(f"inputs {on}: electrons sent back to {result.echoes}")
        for name, fired in result.fired.items():
            if len(fired) > 1:
                raise VerifyError(f"inputs {on}: output {name} fires more than once: {fired}")
            if fired and delay.setdefault(name, fired[0]) != fired[0]:
                raise VerifyError(
                    f"output {name}: delay depends on the inputs, {delay[name]} or {fired[0]}"
                )
        table.append((inputs, {name: bool(fired) for name, fired in result.fired.items()}))
    if delay.keys() != variant.outputs.keys():
        raise VerifyError(f"never fires: {sorted(variant.outputs.keys() - delay.keys())}")

    timed = replace(variant, delay=delay)
    return Probe(delay, table, find_period(timed, lambda i: next(o for t, o in table if t == i)))


def find_period(variant: Variant, logic: Logic) -> int:
    """The smallest period from which on the element works, up to MAX_PERIOD."""
    smallest = None
    for period in range(MAX_PERIOD, MIN_PERIOD - 1, -1):
        try:
            verify(variant, logic, period)
        except VerifyError:
            break
        smallest = period
    if smallest is None:
        raise VerifyError(f"does not work even with the period {MAX_PERIOD}")
    return smallest
