"""Simulation of a circuit as a model: signals that move between calls of logic().

It knows only when signals arrive, not the cells of WireWorld, so its time depends on the
number of signals and not on the size of the circuit or on the generations between them.
"""

from __future__ import annotations

from collections import Counter
from heapq import heappop, heappush
from itertools import count, takewhile
from math import gcd
from typing import TYPE_CHECKING

from .entity import Entity, Shows
from .grid import HEAD
from .wire import WIRE_PERIOD

if TYPE_CHECKING:
    from .circuit import Circuit, Connection, Endpoint, Part


class SimulationError(ValueError):
    pass


class Simulation:
    """It starts with the inputs of the circuit that are set and the electrons on its wires."""

    def __init__(self, circuit: Circuit) -> None:
        assert circuit.element  # compiled, so the delays of the wires are known
        self.time = 0
        # How long after its slot each output gets its signal.
        self._delays = circuit.element.variants[0].delay
        self._inputs = {name: pin for name, pin in circuit.pins.items() if pin.source}
        self._outputs = {pin: name for name, pin in circuit.pins.items() if not pin.source}
        self._links: dict[Endpoint, list[Connection]] = {}
        # A nested circuit is not simulated apart: its ports lead to its pins and back.
        self._through: dict[Endpoint, Endpoint] = {}
        # The port that a signal comes to, or a part without inputs, which fires by itself.
        self._owners: dict[Endpoint | Part, tuple[Part, str | None]] = {}
        self._periods: dict[Part, int] = {}
        self._entities: dict[Part, Entity] = {}
        # What can be seen, by its name, and how far apart the signals are that keep it lit.
        self._visible: dict[str, tuple[Part, int]] = {}
        self._places: dict[str, tuple[int, int]] = {}
        self._last: dict[Part | Endpoint, int] = {}
        self._order = count()
        self._queue: list[tuple[int, int, Endpoint | Part]] = []
        # The outputs that got a signal, by generation, and how many run_until() has seen.
        self._changes: list[tuple[int, set[str]]] = []
        self._seen = 0
        self._started: list[tuple[Endpoint, int]] = []
        self._connect(circuit)
        # From the left to the right, as one reads them in the picture.
        self._visible = {name: self._visible[name] for name in sorted(self._visible, key=self._places.__getitem__)}
        for sink, time in self._started:
            self._deliver(sink, time)
        self.send(*(name for name, on in circuit.input.items() if on))

    def _connect(self, circuit: Circuit, place: str = '', left: int = 0, top: int = 0) -> None:
        self._started += circuit.started
        for link in circuit.connections:
            self._links.setdefault(link.source, []).append(link)
        # Only what can be seen needs a name here, so the label of an output may be the one of the lamp on its wire.
        lights = {part for part in circuit.parts if isinstance(part.entity, Entity) and part.entity.shows is not None}
        labels = {what: ' '.join(text.split()) for text, what in circuit.labels if what in lights}
        times = Counter(labels.values())
        names = {part: text for part, text in labels.items() if times[text] == 1}
        for part in circuit.parts:
            if not isinstance(part.entity, Entity):
                for name, pin in part.entity.pins.items():
                    outer = part.ports[name]
                    self._through |= {outer: pin} if pin.source else {pin: outer}
                # Its own coordinates begin anywhere, and a pin tells where they are here.
                corner = next(
                    (
                        (part.ports[name].at[0] - pin.at[0], part.ports[name].at[1] - pin.at[1])
                        for name, pin in part.entity.pins.items()
                    ),
                    part.at,
                )
                self._connect(part.entity, f'{place}{part.name}.', left + corner[0], top + corner[1])
                continue
            if not part.variant.period:
                raise SimulationError(f'{part.name} has no period in its definition')
            period = self._periods[part] = part.variant.period.least
            self._entities[part] = (part.fresh or part.entity).copy()
            if part.entity.shows is not None:
                apart = gcd(*(circuit.apart(part.ports[name]) for name in part.variant.inputs)) or period
                name = place + names.get(part, part.name)
                self._visible[name] = part, apart
                self._places[name] = left + part.at[0], top + part.at[1]
            self._owners |= {part.ports[name]: (part, name) for name in part.variant.inputs}
            if not part.variant.inputs:
                self._owners[part] = (part, None)
                heappush(self._queue, (0, next(self._order), part))
            elif part.variant.clocked:
                # It worked before the start, and what comes out of it since then counts.
                self._owners[part] = (part, None)
                before = -(-max(part.variant.delay.values(), default=0) // period)
                heappush(self._queue, (-before * period, next(self._order), part))
            elif HEAD in part.variant.cells.values():
                raise SimulationError(f'{part.name} has electrons at the start, and the model does not know their way')

    def _emit(self, source: Endpoint, time: int) -> None:
        for link in self._links.get(source, []):
            self._deliver(link.sink, time + link.delay)

    def _deliver(self, sink: Endpoint, time: int) -> None:
        if sink in self._through:
            self._emit(self._through[sink], time)
        else:
            heappush(self._queue, (time, next(self._order), sink))

    def _meet(self, what: Part | Endpoint, time: int, period: int) -> None:
        if what in self._last and time - self._last[what] < period:
            raise SimulationError(
                f'{what.name} gets signals in the generations {self._last[what]} and {time}, '
                f'they have to be at least {period} apart'
            )
        self._last[what] = time

    def _process(self) -> None:
        """All that happens in the generation of the next event."""
        time = self._queue[0][0]
        changed: set[str] = set()
        arrived: dict[Part, set[str]] = {}
        ticks: set[Part] = set()
        while self._queue and self._queue[0][0] == time:
            _, _, target = heappop(self._queue)
            if target in self._outputs:
                self._meet(target, time, WIRE_PERIOD)
                changed.add(self._outputs[target])
                continue
            part, name = self._owners[target]
            names = arrived.setdefault(part, set())
            if name is None:
                ticks.add(part)
                heappush(self._queue, (time + self._periods[part], next(self._order), part))
            else:
                names.add(name)
        for part, names in arrived.items():
            if part in self._owners and part not in ticks and names:
                raise SimulationError(
                    f'{part.name} gets a signal in the generation {time}, which is not a multiple of '
                    f'{self._periods[part]}, the period of its clock'
                )
            self._meet(part, time, self._periods[part])
            entity = self._entities[part]
            entity.input.update({name: name in names for name in entity.input})
            entity.logic()
            for name, delay in part.variant.delay.items():
                if entity.output[name] and time + delay >= 0:
                    self._emit(part.ports[name], time + delay)
        if changed:
            self._changes.append((time, changed))

    def _process_until(self, time: int) -> None:
        while self._queue and self._queue[0][0] <= time:
            self._process()

    def send(self, *names: str, at: int | None = None) -> None:
        """Put signals on inputs, now or in a later generation."""
        at = self.time if at is None else at
        if at < self.time:
            raise SimulationError(f'generation {at} is over, it is {self.time} now')
        for name in names:
            if name not in self._inputs:
                raise SimulationError(f'no such input: {name}')
            self._emit(self._inputs[name], at)

    @property
    def output(self) -> dict[str, bool]:
        """The outputs that have an electron on them in this very generation."""
        self._process_until(self.time)
        # They are in order, and a long run has too many of them to look at all.
        last = takewhile(lambda change: change[0] == self.time, reversed(self._changes))
        now = {name for _, names in last for name in names}
        return {name: name in now for name in self._outputs.values()}

    @property
    def history(self) -> dict[str, list[int]]:
        """The generations in which each output got an electron, until now."""
        self._process_until(self.time)
        return {
            name: [t for t, names in self._changes if name in names and t <= self.time]
            for name in self._outputs.values()
        }

    def word(self, name: str, bits: int, period: int, start: int = 0) -> int:
        """The number that comes out on an output one bit after another, from the lowest one.

        Its first bit belongs to the signals that the circuit got in the generation start, and the delay of the output is added to it. When
        the last bit is not there yet, the simulation goes forward to it.
        """
        if name not in self._delays:
            raise SimulationError(f'no such output: {name}')
        first = start + self._delays[name]
        last = first + (bits - 1) * period
        if last > self.time:
            self.run(last - self.time)
        times = {time for time, names in self._changes if name in names}
        return sum((first + bit * period in times) << bit for bit in range(bits))

    @property
    def shows(self) -> dict[str, Shows]:
        """What one can see on the lamps and the displays, by their labels, or by their names without one,
        from the left to the right.

        It is what the signals say that are there now. The light itself is later, as it needs time to fill a bar or a pixel.
        """
        self._process_until(self.time)
        seen: dict[str, Shows] = {}
        for name, (part, apart) in self._visible.items():
            entity = self._entities[part]
            if not part.variant.clocked and self.time - self._last.get(part, -apart) >= apart:
                # Nobody asks an element without a clock when no signal comes.
                entity = entity.copy()
                entity.input.update(dict.fromkeys(entity.input, False))
                entity.logic()
            assert entity.shows is not None
            seen[name] = entity.shows
        return seen

    def run(self, generations: int) -> dict[str, bool]:
        """Go forward by a number of generations and return the outputs of the last one."""
        self.time += generations
        output = self.output
        self._seen = len(self._changes)
        return output

    def run_until(self, limit: int = 10_000, /, **wanted: bool) -> int | None:
        """Go forward until outputs get electrons, and return the generation, or None.

        Without arguments any output will do. With them, as Sum=True, Carry=False, it stops
        in the first generation with a signal in which all these outputs are as wanted.
        """
        unknown = wanted.keys() - self._outputs.values()
        if unknown:
            raise SimulationError(f'no such output: {", ".join(sorted(unknown))}')
        end = self.time + limit
        while True:
            while self._seen < len(self._changes):
                time, names = self._changes[self._seen]
                self._seen += 1
                if all((name in names) == bool(value) for name, value in wanted.items()):
                    self.time = time
                    return time
            if not self._queue or self._queue[0][0] > end:
                self.time = end
                return None
            self._process()
