"""Test bench: an element run as WireWorld against its logic()."""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from itertools import product

from .circuit import Circuit
from .element import Variant
from .entity import Entity
from .golly import bgolly_engine
from .grid import CONDUCTOR, HEAD, TAIL, Grid, Point

type Engine = Callable[[Grid, int], Grid]
type Inputs = dict[str, bool]
type Outputs = dict[str, bool]
type Logic = Callable[[Inputs], Outputs]

# Slots checked for an element without inputs, such as a clock.
FREE_SLOTS = 8
# More slots than that are not checked, but a sample of them.
MOST_SLOTS = 256
# Generations after the last signal in which an echo or an oscillation has to show up.
SETTLE = 24
# The electron of a wire and the cell behind it: signals cannot be closer than that.
MIN_PERIOD = 3
MAX_PERIOD = 24
# Signals farther apart than the period have to work too.
SPARE_PERIODS = 4
# Slots without signals in which an element has to keep its state.
PAUSE = 4

ENGINES: dict[str, Engine] = {'wireworld': Grid.run, 'bgolly': bgolly_engine}


class VerifyError(AssertionError):
    pass


@dataclass
class Bench:
    """What a run has shown: when each output fired, and electrons sent back to the inputs."""

    fired: dict[str, list[int]]
    echoes: dict[str, int] = field(default_factory=dict[str, int])


def bench(
    variant: Variant,
    slots: list[Inputs],
    period: int,
    time: int,
    engine: Engine,
    start: int = 0,
) -> Bench:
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
            raise VerifyError(f'the wire of port {port} runs into the element')
        grid.update(dict.fromkeys(wire, CONDUCTOR))
    for number, slot in enumerate(slots):
        for name, value in slot.items():
            if value:
                wire = lead(name)
                grid[wire[start + number * period]] = HEAD
                grid[wire[start + number * period + 1]] = TAIL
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
    return [dict(zip(names, bits, strict=True)) for bits in product((False, True), repeat=len(names))]


def stimulus(variant: Variant) -> list[Inputs]:
    """Slots in which each combination of the inputs is followed by each other one.

    Their number grows as 4 to the power of the inputs, so it is a sample with more than 4 of
    them, always the same one: each combination in a random order, as long as they fit.
    """
    if not variant.inputs:
        return [{}] * FREE_SLOTS
    if 4 ** len(variant.inputs) > MOST_SLOTS:
        rng = random.Random(0)
        names = list(variant.inputs)
        slots: list[Inputs] = []
        while len(slots) < MOST_SLOTS:
            if 2 ** len(names) <= MOST_SLOTS:
                every = combinations(variant)
                slots += rng.sample(every, len(every))
            else:
                slots.append({name: rng.random() < 0.5 for name in names})
        return slots
    every = combinations(variant)
    slots = [every[0]]
    # An Eulerian circuit over all ordered pairs, found greedily: the highest unused first.
    unused = {i: list(range(len(every))) for i in range(len(every))}
    current = 0
    while unused[current]:
        current = unused[current].pop()
        slots.append(every[current])
    if variant.clocked:
        # It may have a memory, so each combination comes after a pause as well, in both orders.
        for inputs in every + every[::-1]:
            slots += [inputs, *[every[0]] * PAUSE]
    return slots


def compare(
    variant: Variant,
    slots: list[Inputs],
    period: int,
    start: int,
    expect: Callable[[int], dict[str, list[int]]],
    engine: Engine,
) -> None:
    """Raise VerifyError unless the outputs fire in the generations that expect(time) gives.

    The slots begin in the generation start and time is the one when the run is over.
    """
    latest = max(variant.delay.values(), default=0)
    time = start + (len(slots) - 1) * period + latest + (SETTLE if variant.inputs else 0)
    expected = expect(time)
    result = bench(variant, slots, period, time, engine, start)
    for name in variant.outputs:
        if result.fired[name] != expected[name]:
            wrong = min(set(expected[name]) ^ set(result.fired[name]))
            kind = 'missing' if wrong in expected[name] else 'unexpected'
            raise VerifyError(f'output {name}, period {period}: {kind} signal in generation {wrong}')
    if result.echoes:
        raise VerifyError(f'period {period}: electrons sent back to inputs {result.echoes}')


def verify(variant: Variant, logic: Logic, period: int, engine: Engine = Grid.run) -> None:
    """Raise VerifyError unless the outputs fire exactly when logic() and delay say."""
    slots = stimulus(variant)
    before = after = 0
    if variant.inputs and variant.clocked:
        # Its clock works before the first slot and after the last one too.
        latest = max(variant.delay.values(), default=0)
        before = -(-latest // period)
        after = (latest + SETTLE) // period + 1
    idle = dict.fromkeys(variant.inputs, False)
    values = [logic(slot) for slot in [idle] * before + slots + [idle] * after]

    def expect(time: int) -> dict[str, list[int]]:
        fired = {
            name: [n * period + delay for n, out in enumerate(values, -before) if out[name]]
            for name, delay in variant.delay.items()
        }
        return {name: [t for t in times if 0 <= t <= time] for name, times in fired.items()}

    compare(variant, slots, period, 0, expect, engine)


def first_slot(variant: Variant, period: int) -> int:
    """The generation in which the inputs of a circuit may start, after the electrons that it has at the start."""
    if HEAD not in variant.cells.values():
        return 0
    start = max(variant.delay.values(), default=0) + period
    # The inputs keep the time of the clocks, which count from the generation 0.
    return start + -start % period


def verify_circuit(circuit: Circuit, period: int, engine: Engine = Grid.run) -> None:
    """Raise VerifyError unless the outputs fire exactly when the simulation of the model says."""
    variant = circuit.element.variants[0]
    slots = stimulus(variant)
    circuit.input.update(dict.fromkeys(circuit.input, False))
    simulation = circuit.simulate()
    start = first_slot(variant, period)
    for number, slot in enumerate(slots):
        simulation.send(*(name for name, on in slot.items() if on), at=start + number * period)

    def expect(time: int) -> dict[str, list[int]]:
        simulation.run(time)
        return simulation.history

    compare(variant, slots, period, start, expect, engine)


def check_entity(make: Callable[[], Entity | Circuit], variant: int = 0, engine: Engine = Grid.run) -> None:
    """Verify an element or a circuit with its period and with a few longer ones.

    With a clock inside, the longer ones are its multiples, or the signals would miss it.

    An element is made anew for each period, so that no state is left from the one before. A circuit
    is not, as its simulation works on copies of the elements, and compiling it takes most of the time.
    """
    entity = make()
    shape = entity.element.variants[variant]
    if shape.period is None:
        raise VerifyError('no period in the definition')
    least = shape.period.least
    if not shape.inputs or (shape.clocked and isinstance(entity, Entity)):
        # It keeps its own period.
        periods = [least]
    elif shape.clocked:
        periods = [least * times for times in range(1, SPARE_PERIODS + 1)]
    else:
        periods = [period for period in range(least, least + SPARE_PERIODS) if period in shape.period]
        if shape.period.most is not None:
            periods = sorted({*periods, shape.period.most})
    for period in periods:
        subject = entity if isinstance(entity, Circuit) else make()
        if isinstance(subject, Circuit):
            verify_circuit(subject, period, engine)
            continue

        def logic(inputs: Inputs, subject: Entity = subject) -> Outputs:
            before = subject.copy()
            subject.input.update(inputs)
            subject.logic()
            if subject.registered:
                before.input.update(dict.fromkeys(inputs, False))
                before.logic()
                if before.output != subject.output:
                    raise VerifyError(f'it is registered, but its outputs depend on the inputs of the slot: {inputs}')
            return dict(subject.output)

        verify(subject.element.variants[variant], logic, period, engine)


@dataclass
class Probe:
    """Timing and truth table of a combinational element, taken from its simulation."""

    delay: dict[str, int]
    table: list[tuple[Inputs, Outputs]]
    period: int


def probe(variant: Variant, engine: Engine = Grid.run) -> Probe:
    time = 4 * (variant.width + variant.height) + SETTLE
    delay: dict[str, int] = {}
    table: list[tuple[Inputs, Outputs]] = []
    for inputs in combinations(variant):
        result = bench(variant, [inputs], MIN_PERIOD, time, engine)
        on = [name for name, value in inputs.items() if value]
        if result.echoes:
            raise VerifyError(f'inputs {on}: electrons sent back to {result.echoes}')
        for name, fired in result.fired.items():
            if len(fired) > 1:
                raise VerifyError(f'inputs {on}: output {name} fires more than once: {fired}')
            if fired and delay.setdefault(name, fired[0]) != fired[0]:
                raise VerifyError(f'output {name}: delay depends on the inputs, {delay[name]} or {fired[0]}')
        table.append((inputs, {name: bool(fired) for name, fired in result.fired.items()}))
    if delay.keys() != variant.outputs.keys():
        raise VerifyError(f'never fires: {sorted(variant.outputs.keys() - delay.keys())}')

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
        raise VerifyError(f'does not work even with the period {MAX_PERIOD}')
    return smallest
