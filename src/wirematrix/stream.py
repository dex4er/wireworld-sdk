"""Signals that come to a circuit while it works, and its answers, as in a pipe of a shell."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections import deque
from collections.abc import Callable, Generator, Iterable

from .circuit import Circuit
from .element import DIRECTIONS, Port
from .entity import Entity, Model, Shows
from .golly import Session, Window
from .grid import HEAD, Grid
from .verify import Inputs, Outputs, first_slot

# Gets the generation and what the lamps and the displays show from it on.
type Watcher = Callable[[int, dict[str, Shows]], None]


class StreamError(ValueError):
    pass


class _Runner(ABC):
    """A circuit in motion, which stands still between two calls of go()."""

    @abstractmethod
    def go(self, time: int, names: list[str]) -> set[str]:
        """Go forward to this generation, put signals on inputs, and return the outputs that have one then."""

    def close(self) -> None:  # noqa: B027
        """Only an engine that is a program of its own has something to stop."""


class _Model(_Runner):
    def __init__(self, circuit: Circuit, watcher: Watcher | None = None) -> None:
        self.simulation = circuit.simulate()
        self.watcher = watcher
        period = circuit.element.variants[0].period
        # Nothing changes more often than the signals come.
        self.step = period.least if period else 1
        self.shown: dict[str, Shows] | None = None

    def look(self) -> None:
        if not self.watcher:
            return
        shows = self.simulation.shows
        if shows != self.shown:
            self.watcher(self.simulation.time, shows)
        self.shown = shows

    def go(self, time: int, names: list[str]) -> set[str]:
        # First the signals, as all that comes to an element in a generation has to be known at once.
        self.simulation.send(*names, at=time)
        if self.watcher:
            if self.shown is None:
                self.look()
            while self.simulation.time + self.step < time:
                self.simulation.run(self.step)
                self.look()
        output = self.simulation.run(time - self.simulation.time)
        self.look()
        return {name for name, on in output.items() if on}


class _Cells(_Runner):
    def __init__(self, circuit: Circuit) -> None:
        self.variant = circuit.element.variants[0]
        self.grid = Grid(self.variant.cells)
        self.time = 0

    def go(self, time: int, names: list[str]) -> set[str]:
        self.grid = self.grid.run(time - self.time)
        self.time = time
        # A port is the end of a wire, so a head without a tail has only one way to go.
        self.grid.update({self.variant.inputs[name].at: HEAD for name in names})
        return {name for name, port in self.variant.outputs.items() if self.grid[port.at] == HEAD}


class _Golly(_Runner):
    def __init__(self, circuit: Circuit, start: Callable[[Grid, str], Session | Window]) -> None:
        self.variant = circuit.element.variants[0]
        self.session = start(self.variant.cells, circuit.name)
        self.time = 0

    def go(self, time: int, names: list[str]) -> set[str]:
        generations, self.time = time - self.time, time
        heads = [self.variant.inputs[name].at for name in names]
        ports = self.variant.outputs
        states = self.session.run(generations, heads, [port.at for port in ports.values()])
        return {name for name, state in zip(ports, states, strict=True) if state == HEAD}

    def close(self) -> None:
        self.session.close()


def _bgolly(circuit: Circuit) -> _Runner:
    return _Golly(circuit, lambda grid, _: Session(grid))


def _window(circuit: Circuit, speed: int = Window.SPEED) -> _Runner:
    return _Golly(circuit, lambda grid, name: Window(grid, name, speed))


STREAM_ENGINES: dict[str, Callable[..., _Runner]] = {
    'model': _Model,
    'wireworld': _Cells,
    'bgolly': _bgolly,
    'golly': _window,
}


def alone(kind: Model | type[Model], period: int | None = None) -> Circuit:
    """A circuit of a single element, whose pins are its ports."""
    element = Entity(kind).element
    circuit = Circuit(element.name, period)
    # The pins need the place of the ports, so the shape is chosen here. When none works, the circuit tells why.
    works = [number for number, shape in enumerate(element.variants) if period is None or shape.takes(period)]
    part = circuit.add(kind, at=(0, 0), variant=works[0] if works else 0)
    shape = part.variant
    sides = {direction: side for side, direction in DIRECTIONS.items()}
    edges = {'N': (1, 0), 'E': (0, shape.width - 1), 'S': (1, shape.height - 1), 'W': (0, 0)}

    def on_edge(port: Port) -> bool:
        axis, value = edges[sides[port.facing]]
        return port.at[axis] == value

    # A pin has to be on the edge, so a shape with a port behind it needs wires.
    direct = all(map(on_edge, shape.ports.values()))
    for name, port in shape.ports.items():
        at = port.at if direct else None
        if name in shape.inputs:
            circuit.add_input(name, at, sides[port.facing]) >> part.ports[name]
        else:
            part.ports[name] >> circuit.add_output(name, at, sides[port.facing])
    return circuit


class Stream:
    """A circuit that takes the signals of a slot each period, and gives the outputs that belong to them.

    With wait, the next slot comes only when the answer to the one before is there, or the next so many
    slots, when they belong together, as the bits of a number that come one after another.

    A watcher gets what the lamps and the displays show, each time that it changes. Only the model knows it.

    Only the engine golly has a speed, from 1 to 10, as somebody watches it. All the others are as fast as they can be.
    """

    def __init__(
        self,
        circuit: Circuit,
        period: int | None = None,
        engine: str = 'model',
        wait: bool = False,
        together: int = 1,
        speed: int | None = None,
        watcher: Watcher | None = None,
    ) -> None:
        if watcher and engine != 'model':
            raise StreamError(f'only the engine model knows what lamps and displays show, not {engine}')
        if speed is not None and engine != 'golly':
            raise StreamError(f'only the engine golly has a speed, not {engine}')
        if speed is not None and not 1 <= speed <= Window.SPEEDS:
            raise StreamError(f'the speed is from 1 to {Window.SPEEDS}, not {speed}')
        self.circuit = circuit
        # What the circuit has on its inputs at the start would come before the first slot.
        circuit.input.update(dict.fromkeys(circuit.input, False))
        self.variant = variant = circuit.element.variants[0]
        if not variant.outputs and not watcher:
            raise StreamError(f'{circuit.name} has no output, so there is nothing to read')
        assert variant.period
        least = variant.period.least
        self.period = least if period is None else period
        if variant.clocked and self.period % least:
            raise StreamError(f'{circuit.name} has a clock inside, so the period is a multiple of {least}')
        if not variant.clocked and self.period not in variant.period:
            raise StreamError(f'{circuit.name} works with the period {variant.period}, not {self.period}')
        self.engine = engine
        self.speed = speed
        self.watcher = watcher
        # When the last output of a slot is there, after its signals.
        self.latest = max(variant.delay.values(), default=0)
        self.start = first_slot(variant, self.period)
        self._together = together
        # Generations without a new slot, after the ones that belong together.
        self._pause = self.latest // self.period * self.period if wait else 0
        # How long the slots that belong together take, with the pause.
        self.step = self.period * together + self._pause
        # How many slots more have to come before the answer to the first one, or none when the pause is for that.
        self.behind = 0 if wait else self.latest // self.period

    def answers(self, slots: Iterable[Inputs]) -> Generator[Outputs]:
        """The outputs for each slot, as soon as they are known. A slot is taken only when it is needed."""
        options = {
            name: value for name, value in (('speed', self.speed), ('watcher', self.watcher)) if value is not None
        }
        runner = STREAM_ENGINES[self.engine](self.circuit, **options)
        # What to do in a generation: the inputs that get a signal, and the outputs to read, each with its answer.
        sent: dict[int, list[str]] = {}
        read: dict[int, list[tuple[str, Outputs]]] = {}
        waiting: deque[tuple[int, Outputs]] = deque()

        def go_before(end: int | None) -> Generator[Outputs]:
            for time in sorted(t for t in sent.keys() | read.keys() if end is None or t < end):
                heads = runner.go(time, sent.pop(time, []))
                for name, answer in read.pop(time, []):
                    answer[name] = name in heads
                while waiting and waiting[0][0] <= time:
                    yield waiting.popleft()[1]

        try:
            start = self.start
            for number, slot in enumerate(slots, 1):
                sent[start] = [name for name, on in slot.items() if on]
                answer: Outputs = dict.fromkeys(self.variant.outputs, False)
                for name, delay in self.variant.delay.items():
                    read.setdefault(start + delay, []).append((name, answer))
                waiting.append((start + self.latest, answer))
                start += self.period + (0 if number % self._together else self._pause)
                # What comes in the next slot is not known yet, so only up to it.
                yield from go_before(start)
            yield from go_before(None)
        finally:
            runner.close()
