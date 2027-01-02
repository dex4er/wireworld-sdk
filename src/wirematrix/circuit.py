"""Circuits: elements placed by hand and joined by wires that are routed here."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, field, replace
from functools import cache
from itertools import pairwise, product
from math import gcd, lcm
from types import SimpleNamespace

from .element import DIRECTIONS, Element, ElementError, Light, Period, Port, Variant
from .entity import Entity, Model, Signals
from .font import write
from .grid import CONDUCTOR, HEAD, TAIL, Bounds, CollisionError, Grid, Layout, Point
from .placement import ORDERS, Block, Feed, Loose, arrange, beside, placements
from .simulation import Simulation
from .wire import WIRE_PERIOD, Net, RouteError, around, branch, lengthen, obstacles, route

# How far outside of the placed elements a wire may go around them.
ROUTE_MARGIN = 10
# The empty cells between two labels, more than between two letters.
LABEL_SPACING = 3
# How often to look whether a composite works in its rhythm already.
SETTLE_ATTEMPTS = 16


class CircuitError(ValueError):
    pass


class TimingError(CircuitError):
    pass


class Placed:
    """What has a place in a circuit, its own one or found when the circuit is compiled."""

    name: str
    place: Point | None

    @property
    def at(self) -> Point:
        if self.place is None:
            raise CircuitError(f'{self.name} has no place until the circuit is compiled')
        return self.place


@dataclass(eq=False)
class Endpoint(Placed):
    """One end of a connection: a port of a placed element, or a pin of the circuit."""

    circuit: Circuit
    name: str
    place: Point | None
    # Signals come out of a source: an output of an element, or an input of the circuit.
    source: bool

    def __rshift__(self, other: Endpoint) -> Connection:
        return self.circuit.connect(self, other)


class Connection:
    """A wire between two endpoints, whose path is found when the circuit is compiled."""

    def __init__(self, source: Endpoint, sink: Endpoint) -> None:
        self.source = source
        self.sink = sink
        self.delay = 0
        self._electrons: tuple[int, ...] = ()

    @property
    def name(self) -> str:
        return f'{self.source.name} >> {self.sink.name}'

    @property
    def electrons(self) -> tuple[int, ...]:
        """The electrons at the start, each one as its number of steps after the source."""
        return self._electrons

    @electrons.setter
    def electrons(self, steps: Iterable[int]) -> None:
        electrons = sorted(set(steps))
        for before, after in zip([1 - WIRE_PERIOD, *electrons], electrons, strict=False):
            if after - before < WIRE_PERIOD:
                raise CircuitError(f'{self.name}: electrons have to be on steps from 1, {WIRE_PERIOD} apart')
        self.source.circuit.changed()
        self._electrons = tuple(electrons)

    def put(self, *steps: int) -> Connection:
        """Add electrons to the start of the wire."""
        self.electrons = (*self.electrons, *steps)
        return self


@dataclass(eq=False)
class Part(Placed):
    """An element placed in a circuit, with its ports as attributes."""

    name: str
    entity: Entity | Circuit
    # The shapes to choose from when the circuit is compiled, and the one that is chosen.
    shapes: list[Variant]
    variant: Variant
    place: Point | None = None
    ports: dict[str, Endpoint] = field(default_factory=dict[str, Endpoint])
    # The element before any logic(), as a simulation starts with the state that is in the cells.
    fresh: Entity | None = None
    orientation: str = 'r0'

    @property
    def registered(self) -> bool:
        return isinstance(self.entity, Entity) and self.entity.registered

    @property
    def moving(self) -> bool:
        return isinstance(self.entity, Entity) and self.entity.moving

    def move(self, at: Point) -> None:
        self.place = at
        for name, port in self.variant.ports.items():
            self.ports[name].place = (at[0] + port.at[0], at[1] + port.at[1])

    def __getattr__(self, name: str) -> Endpoint:
        try:
            return self.__dict__['ports'][name]
        except KeyError:
            raise AttributeError(f'no such port: {name}') from None


@dataclass(eq=False)
class Label:
    """A text, where it is written, and what it is about."""

    text: str
    at: Point | Part | Endpoint
    about: Part | Endpoint | None
    # The top left corner, known once the circuit is compiled.
    place: Point | None = None


class Ways:
    """Which elements lead to which ones, over any number of others."""

    def __init__(self, links: Iterable[tuple[Part, Part]]) -> None:
        self._next: dict[Part, set[Part]] = {}
        for source, target in links:
            self.add(source, target)

    def add(self, source: Part, target: Part) -> None:
        self._next.setdefault(source, set()).add(target)

    def lead(self, start: Part, goal: Part) -> bool:
        seen, waiting = {start}, [start]
        while waiting:
            part = waiting.pop()
            if part is goal:
                return True
            new = self._next.get(part, set[Part]()) - seen
            seen |= new
            waiting += new
        return False


class Circuit:
    """A circuit has the interface of an Entity: element, input, output and logic()."""

    def __init__(self, name: str, period: int | None = None) -> None:
        """The signals of its inputs come each period, which is found when the circuit is compiled without it."""
        if period is not None and period < WIRE_PERIOD:
            raise CircuitError(f'signals on a wire are at least {WIRE_PERIOD} generations apart, not {period}')
        self.name = name
        self.period = period
        self.input = Signals(SimpleNamespace(), ())
        self.output = Signals(SimpleNamespace(), ())
        self.parts: list[Part] = []
        self.pins: dict[str, Endpoint] = {}
        self._facings: dict[Endpoint, Point] = {}
        # The pins and the elements without a place of their own.
        self._loose: list[Endpoint] = []
        self._loose_parts: list[Part] = []
        self.written: list[Label] = []
        # The ways of the wires and the top left corner of the shape, in the coordinates of at, once it is compiled.
        self.paths: dict[Connection, list[Point]] = {}
        self.corner: Point = (0, 0)
        self._names: dict[Part, str] = {}
        self._starts: dict[Part, int] = {}
        self._drivers: dict[Endpoint, Connection] = {}
        # The first signals from the electrons on the wires, by sink and generation.
        self._started: set[tuple[Endpoint, int]] = set()
        self._element: Element | None = None
        self._placed = False
        self._late: set[Endpoint] | None = None
        self._loop = 0
        # How far apart the signals of each source are.
        self._apart: dict[Endpoint, int] = {}

    @property
    def connections(self) -> list[Connection]:
        return list(self._drivers.values())

    @property
    def texts(self) -> list[str]:
        """The texts of all the labels."""
        return [label.text for label in self.written]

    @property
    def labels(self) -> list[tuple[str, Part | Endpoint]]:
        """The ones that are about something, with what it is."""
        return [(label.text, label.about) for label in self.written if label.about]

    @property
    def visible(self) -> dict[Part, str]:
        """The elements that one can look at, by a name, a label that no other one has, or their own names."""
        lights = [part for part in self.parts if isinstance(part.entity, Entity) and part.entity.shows is not None]
        labels = {what: ' '.join(text.split()) for text, what in self.labels if what in lights}
        labels |= self._names
        times = Counter(labels.values())
        return {part: labels[part] if times[labels.get(part, '')] == 1 else part.name for part in lights}

    def apart(self, sink: Endpoint) -> int:
        """How many generations apart the signals are that come there, once the circuit is compiled."""
        return self._apart[self._drivers[sink].source]

    @property
    def started(self) -> set[tuple[Endpoint, int]]:
        """Where the electrons on the wires get to, and when, once the circuit is compiled."""
        return self._started

    @property
    def starts(self) -> dict[Part, int]:
        """The generation in which the signals of the first slot meet at each element, once the circuit is compiled."""
        return self._starts

    @property
    def loop(self) -> int:
        """How many generations the longest feedback loop takes, or 0 without one.

        What the memories in the loops keep can change only so often, or the old state is still on its way when it
        is needed. So this is the shortest time from one signal of their clock to the next one.
        """
        assert self.element  # compiled, so the ways are known
        return max([self._loop, *(part.entity.loop for part in self.parts if isinstance(part.entity, Circuit))])

    def changed(self) -> None:
        if self._placed:
            raise CircuitError(f'{self.name} is a part of another circuit, it cannot change now')
        self._element = None
        self._late = None

    def add(
        self, what: Model | type[Model], at: Point | None = None, orientation: str = 'r0', variant: int | None = None
    ) -> Part:
        """Place an element, given by its class or an object, or a circuit.

        The top left corner of its diagram goes to at. Without it, a place is found when the
        circuit is compiled. Without variant, it is the first one that works with the period of the
        signals that come to it, which is known then as well.
        """
        # A circuit has the interface of an entity already.
        entity = what if isinstance(what, Entity | Circuit) else Entity(what)
        if any(part.entity is entity for part in self.parts) or getattr(entity, '_placed', False):
            raise CircuitError(f'{entity.element.name} is placed already, add another object')
        variants = entity.element.variants
        shapes = [shape.oriented(orientation) for shape in (variants if variant is None else [variants[variant]])]
        shape = shapes[0]
        same = sum(part.entity.element.name == entity.element.name for part in self.parts)
        name = entity.element.name + (f'-{same + 1}' if same else '')
        fresh = entity.copy() if isinstance(entity, Entity) else None
        part = Part(name, entity, shapes, shape, fresh=fresh, orientation=orientation)
        for port in shape.ports.values():
            source = port.name in shape.outputs
            part.ports[port.name] = Endpoint(self, f'{name}.{port.name}', None, source)
        self.changed()
        if at is None:
            self._loose_parts.append(part)
        else:
            part.move(at)
        self.parts.append(part)
        if isinstance(entity, Circuit):
            entity._placed = True
        return part

    def add_input(self, name: str, at: Point | None = None, facing: str = 'W') -> Endpoint:
        """A pin for the signals from the outside, whose wire comes from the side of facing.

        Without at, a place on that side is found when the circuit is compiled.
        """
        pin = self._add_pin(name, at, facing, source=True)
        self.input.declare(name)
        return pin

    def add_output(self, name: str, at: Point | None = None, facing: str = 'E') -> Endpoint:
        """A pin for the signals to the outside, as the one of add_input()."""
        pin = self._add_pin(name, at, facing, source=False)
        self.output.declare(name)
        return pin

    def _add_pin(self, name: str, at: Point | None, facing: str, source: bool) -> Endpoint:
        self.changed()
        if name in self.pins:
            raise CircuitError(f'there is a pin {name} already')
        other = next((pin for pin in self.pins.values() if at is not None and pin.place == at), None)
        if other:
            raise CircuitError(f'pins {other.name} and {name} are both at {at}')
        pin = Endpoint(self, name, at, source)
        self.pins[name] = pin
        self._facings[pin] = DIRECTIONS[facing]
        if at is None:
            self._loose.append(pin)
        return pin

    def add_label(self, text: str, at: Point | Part | Endpoint, of: Part | Endpoint | None = None) -> None:
        """Write a text at its top left corner, or in a free place near an element, a port or a pin.

        With a place of its own, of is the element, the port or the pin that it is about, which a flowchart shows.
        """
        if not write(text):
            raise ValueError('a label needs letters')
        for what in (at, of):
            if isinstance(what, Part | Endpoint):
                known = what in self.parts if isinstance(what, Part) else what.circuit is self
                if not known:
                    raise CircuitError(f'{what.name} is of a different circuit')
        self.changed()
        self.written.append(Label(text, at, of or (at if isinstance(at, Part | Endpoint) else None)))

    def name_light(self, part: Part, name: str) -> None:
        """A name for what one can look at, as a label that is not written."""
        self._names[part] = name

    def connect(self, source: Endpoint, sink: Endpoint) -> Connection:
        if source.circuit is not self or sink.circuit is not self:
            raise CircuitError(f'{source.name} and {sink.name} are of different circuits')
        if not source.source or sink.source:
            raise CircuitError(f'{source.name} >> {sink.name}: signals go from an output to an input')
        if sink in self._drivers:
            raise CircuitError(f'{sink.name} is connected already, an input takes one wire')
        self.changed()
        self._drivers[sink] = Connection(source, sink)
        return self._drivers[sink]

    def ground(self, sink: Endpoint) -> None:
        """Leave an input of an element without a wire on purpose. There is never a signal, so it is always 0."""
        part = next((part for part in self.parts if sink in part.ports.values()), None)
        if part is None or sink.source:
            raise CircuitError(f'{sink.name} is not an input of an element in {self.name}')
        if sink in self._drivers:
            raise CircuitError(f'{sink.name} is connected already')
        self.changed()
        name = next(name for name, port in part.ports.items() if port is sink)

        def without(shape: Variant) -> Variant:
            return replace(shape, inputs={other: port for other, port in shape.inputs.items() if other != name})

        # It is no port of this part any more, only the end of a wire inside of it, and logic() finds no signal there.
        chosen = part.shapes.index(part.variant)
        part.shapes = [without(shape) for shape in part.shapes]
        part.variant = part.shapes[chosen]
        del part.ports[name]

    def _returns(self) -> set[Endpoint]:
        """The inputs of elements where a loop is cut: a registered output comes back there."""
        if self._late is None:
            links = self._links()
            ways = Ways((source, target) for source, target, _ in links)
            self._late = {sink for source, target, sink in links if source.registered and ways.lead(target, source)}
        return self._late

    def _closing(self) -> set[Endpoint]:
        """The ones of them that close a loop with the connections made before, so there the way back begins."""
        late = self._returns()
        links = self._links()
        ways = Ways((source, target) for source, target, sink in links if sink not in late)
        closing: set[Endpoint] = set()
        for source, target, sink in links:
            if sink in late and ways.lead(target, source):
                closing.add(sink)
            else:
                ways.add(source, target)
        return closing

    def _links(self) -> list[tuple[Part, Part, Endpoint]]:
        """The connections between elements, with the port where each one ends."""
        owners = {port: part for part in self.parts for port in part.ports.values()}
        return [
            (owners[link.source], owners[sink], sink)
            for sink, link in self._drivers.items()
            if link.source in owners and sink in owners
        ]

    def _ordered(self, cut: set[Endpoint] | None = None) -> list[Part]:
        """The parts from the inputs to the outputs, each one after those that drive it.

        A loop starts after its memory, whose output is there before the signals of the slot come, or at the
        inputs given as cut.
        """
        sinks = [p.ports[name] for p in self.parts for name in p.variant.inputs]
        sinks += [pin for pin in self.pins.values() if not pin.source]
        loose = [sink.name for sink in sinks if sink not in self._drivers]
        if loose:
            raise CircuitError(f'not connected: {", ".join(loose)}; an input that is not needed goes to ground()')
        cut = self._returns() if cut is None else cut
        known = {pin for pin in self.pins.values() if pin.source}
        waiting = list(self.parts)
        ordered: list[Part] = []
        while waiting:
            ready = [
                part
                for part in waiting
                if all(
                    part.ports[name] in cut or self._drivers[part.ports[name]].source in known
                    for name in part.variant.inputs
                )
            ]
            if not ready:
                names = ', '.join(part.name for part in waiting)
                raise CircuitError(
                    f'a feedback loop without a memory that keeps a bit for the next period, as FlipFlopD: {names}'
                )
            for part in ready:
                waiting.remove(part)
                known |= {part.ports[name] for name in part.variant.outputs}
            ordered += ready
        return ordered

    def logic(self) -> None:
        values = {pin: self.input[name] for name, pin in self.pins.items() if pin.source}
        returned = {self._drivers[sink].source for sink in self._returns()}
        for part in self.parts:
            if isinstance(part.entity, Entity) and returned.intersection(part.ports.values()):
                # What it gives does not depend on its inputs, so a copy tells it before they are known.
                before = part.entity.copy()
                before.logic()
                values |= {part.ports[name]: before.output[name] for name in part.variant.outputs}
        for part in self._ordered():
            for name in part.variant.inputs:
                part.entity.input[name] = values[self._drivers[part.ports[name]].source]
            part.entity.logic()
            for name in part.variant.outputs:
                values[part.ports[name]] = part.entity.output[name]
        for name, pin in self.pins.items():
            if not pin.source:
                self.output[name] = values[self._drivers[pin].source]

    def simulate(self) -> Simulation:
        """The model in motion, from the inputs that are set and the electrons on the wires."""
        return Simulation(self)

    @property
    def element(self) -> Element:
        """The circuit compiled to an element, with its wires routed and its timing checked."""
        if self._element is None:
            self._element = Element(self.name, [self._compile()])
        return self._element

    def _choose(self) -> Period:
        """Find the period of the signals, and the variants that work with it."""
        clocks = {
            part: [shape.period.least for shape in part.shapes if shape.period and shape.clocked] for part in self.parts
        }
        every = lcm(*(clock for some in clocks.values() for clock in some))
        # The clocks that have no other variant leave only their multiples.
        step = lcm(*(some[0] for part, some in clocks.items() if some and len(part.shapes) == 1))
        slowest = max(
            [WIRE_PERIOD, *(shape.period.least for part in self.parts for shape in part.shapes if shape.period)]
        )
        paces = [self.period] if self.period else range(step, slowest + -slowest % every + 1, step)
        # A clock gives the pace, so the others have to keep it. Without one the first variants do,
        # and a clock that only another variant has does not count.
        paced = self.period or any(part.shapes[0].clocked for part in self.parts)
        attempts = [None] if paced else [1, None]
        error: CircuitError | None = None
        for count, pace in product(attempts, paces):
            if pace < WIRE_PERIOD:
                continue
            try:
                self._pace(pace, dict.fromkeys(self.input, pace), {part: part.shapes[:count] for part in self.parts})
            except CircuitError as failed:
                error = failed
                continue
            if any(part.variant.clocked for part in self.parts):
                return Period(pace, pace)
            periods = [part.variant.period for part in self.parts if part.variant.period]
            ends = [period.most for period in periods if period.most is not None]
            return Period(max([WIRE_PERIOD, *(period.least for period in periods)]), min(ends, default=None))
        assert error
        raise error

    def _pace(self, pace: int, inputs: dict[str, int], shapes: dict[Part, list[Variant]]) -> dict[str, int]:
        """Follow the signals that come each pace, and return how far apart they are on the outputs.

        Each part takes the first of its shapes that works, or keeps the one that it has.
        """
        returned = {self._drivers[sink].source for sink in self._returns()}
        # What comes back in a loop is known only after going around it, and then it may be closer.
        guess = dict.fromkeys(returned, pace)
        while True:
            apart = self._apart = self._follow(pace, inputs, shapes, guess)
            found = {source: gcd(apart[source], guess[source]) for source in returned}
            if found == guess:
                return {name: apart[self._drivers[pin].source] for name, pin in self.pins.items() if not pin.source}
            guess = found

    def _follow(
        self, pace: int, inputs: dict[str, int], shapes: dict[Part, list[Variant]], returned: dict[Endpoint, int]
    ) -> dict[Endpoint, int]:
        """How far apart the signals are on each source, when those that come back are as given."""
        apart = {self.pins[name]: every for name, every in inputs.items()} | returned
        for part in self._ordered():
            given = {name: apart[self._drivers[part.ports[name]].source] for name in part.variant.inputs}
            if isinstance(part.entity, Circuit):
                # Its shape is made already.
                # An input without a wire has no signals, so it makes nothing closer.
                every = dict.fromkeys(part.entity.input, pace) | given
                try:
                    given = part.entity._pace(pace, every, {})
                except CircuitError as error:
                    raise CircuitError(f'{part.name}: {error}') from None
            else:
                # All the inputs are in time with each other, so nothing is closer than the common divisor.
                every = gcd(*given.values()) if given else pace
                options = shapes.get(part, [part.variant])
                shape = next((shape for shape in options if shape.takes(every)), None)
                if not shape:
                    periods = ' or '.join(
                        f'multiples of {shape.period}' if shape.clocked else str(shape.period) for shape in options
                    )
                    raise CircuitError(
                        f'{part.name} gets signals {every} generations apart, but it works with {periods}'
                    )
                part.variant = shape
                if shape.period and shape.clocked:
                    given = dict.fromkeys(shape.outputs, shape.period.least)
                else:
                    # An output that needs a signal of some input cannot be faster than this input.
                    needs = part.entity.needs
                    given = {
                        name: lcm(*(given[needed] for needed in needs[name])) if needs[name] else every
                        for name in shape.outputs
                    }
            apart |= {part.ports[name]: given[name] for name in part.variant.outputs}
        return apart

    def _compile(self) -> Variant:
        ordered = self._ordered()
        period = self._choose()
        first: ValueError | None = None
        for spots in self._arrangements():
            for part in self.parts:
                part.move(spots[part.name])
            try:
                layout = Layout()
                for part in self.parts:
                    layout.place(part.variant, *part.at)
                for label in self.written:
                    if isinstance(label.at, tuple):
                        self._write(layout, write(label.text), label.at)
                        label.place = label.at
            except CollisionError as error:
                first = first or error
                continue
            for places in self._placements(layout):
                for pin in self._loose:
                    pin.place = places[pin.name]
                try:
                    return self._build(ordered, layout.copy(), period)
                except (RouteError, TimingError, CollisionError) as error:
                    first = first or error
        assert first
        if not self._loose and not self._loose_parts:
            raise first
        raise type(first)(
            f'no places found for what has no at: {first}; give it at, or another facing or orientation'
        ) from None

    def _arrangements(self) -> Iterable[dict[str, Point]]:
        if not self._loose_parts:
            return [{part.name: part.at for part in self.parts}]
        blocks: dict[Part, Block] = {}
        owners = {port: (part, name) for part in self.parts for name, port in part.ports.items()}
        # The way back of a loop goes around, so it does not tell where an element should be.
        closing = self._closing()
        for part in self._ordered(closing):
            shape = part.variant
            at = None if part in self._loose_parts else part.at
            block = blocks[part] = Block(part.name, shape.width, shape.height, at)
            for name, port in shape.inputs.items():
                source = self._drivers[part.ports[name]].source
                if source in owners and part.ports[name] not in closing:
                    driver, output = owners[source]
                    place = driver.variant.outputs[output].at
                    block.feeds.append(Feed(blocks[driver], place, port.at, port.facing))
        return arrange(list(blocks.values()))

    def _placements(self, layout: Layout) -> Iterator[dict[str, Point]]:
        facings = {part.ports[port.name]: port.facing for part in self.parts for port in part.variant.ports.values()}
        if not self._loose:
            return iter([dict[str, Point]()])
        ends: dict[Endpoint, list[Endpoint]] = {}
        for link in self.connections:
            for end, other in ((link.source, link.sink), (link.sink, link.source)):
                if other in facings:
                    ends.setdefault(end, []).append(other)
        # An output fed by an input of the circuit goes the same way as the other wires from it.
        ends |= {
            sink: ends.get(link.source, []) for sink, link in self._drivers.items() if link.source in self._facings
        }
        loose: list[Loose] = []
        for pin in self._loose:
            # Of several ones, the pin goes to the one in the middle.
            axis = 1 if self._facings[pin][0] else 0
            ports = sorted(ends.get(pin, []), key=lambda port: port.at[axis])
            known = ports[len(ports) // 2] if ports else None
            loose.append(
                Loose(
                    pin.name,
                    self._facings[pin],
                    known.at if known else None,
                    facings[known] if known else (0, 0),
                )
            )
        fixed = [(pin.at, self._facings[pin]) for pin in self._facings if pin not in self._loose]
        around = layout.copy()
        around.add(Grid(), {at for at, _ in fixed}, set())
        # With elements to move as well, it is better to try other places of theirs soon.
        orders = ORDERS // 3 if self._loose_parts else ORDERS
        return placements(loose, fixed, around.bounds(), orders)

    def _build(self, ordered: list[Part], layout: Layout, period: Period) -> Variant:
        """The shape, with all the pins in their places. It adds them and wires to the layout."""
        for pin, (dx, dy) in self._facings.items():
            # The cells beside the pin keep its wires, inside and outside, apart from others.
            x, y = pin.at
            layout.add(Grid({pin.at: CONDUCTOR}), {(x + dy, y + dx), (x - dy, y - dx)}, {pin.at})
        self._separate()
        bounds = x0, y0, x1, y1 = layout.bounds()
        edges = {(-1, 0): (0, x0), (1, 0): (0, x1), (0, -1): (1, y0), (0, 1): (1, y1)}
        # A pin without a place follows the others, so it is not the one to complain about.
        for pin in sorted(self._facings, key=self._loose.__contains__):
            facing = self._facings[pin]
            axis, edge = edges[facing]
            if pin.at[axis] != edge:
                raise CircuitError(
                    f'pin {pin.name} at {pin.at} has to be on the edge of the circuit, '
                    f'at {"xy"[axis]}={edge}, or its wire outside would run into it'
                )

        def widen(margin: int) -> Bounds:
            """The bounds with a margin on the sides without pins, which stay on the edge."""
            west, east, north, south = (0 if DIRECTIONS[side] in self._facings.values() else margin for side in 'WENS')
            return (x0 - west, y0 - north, x1 + east, y1 + south)

        limits = [bounds, widen(ROUTE_MARGIN)]
        try:
            paths = self._route(layout, limits)
            delay = self._equalize(ordered, layout, paths, bounds, widen)
        except (RouteError, TimingError):
            if len({link.source for link in self.connections}) == len(self._drivers):
                raise
            # Wires that part early have more cells of their own, to be made longer.
            paths = self._route(layout, limits, early=True)
            delay = self._equalize(ordered, layout, paths, bounds, widen)
        nets = self._nets(paths)
        for net in nets.values():
            net.place(layout)
        self._start(layout, paths, nets)
        self._label(layout, widen, nets)

        # Wires can take the sides without pins farther. The other sides stay where the pins
        # are, without the reserved cells of a wire that runs along the edge.
        grown = zip(layout.bounds(), bounds, widen(1), strict=True)
        x0, y0, x1, y1 = (now if free != was else was for now, was, free in grown)
        reserved = {(x, y) for x, y in layout.reserved if x0 <= x <= x1 and y0 <= y <= y1}
        self.paths, self.corner = paths, (x0, y0)

        def move(point: Point) -> Point:
            return (point[0] - x0, point[1] - y0)

        def ports(source: bool) -> dict[str, Port]:
            return {
                name: Port(name, move(pin.at), self._facings[pin])
                for name, pin in self.pins.items()
                if pin.source is source
            }

        return Variant(
            width=x1 - x0 + 1,
            height=y1 - y0 + 1,
            cells=layout.cells.map(move),
            reserved=frozenset(map(move, reserved)),
            inputs=ports(True),
            outputs=ports(False),
            delay=delay,
            period=period,
            clocked=any(part.variant.clocked for part in self.parts),
            lights={name: light.moved(move) for name, light in self._lights().items()},
        )

    def _separate(self) -> None:
        """Refuse ports that touch without a connection, as signals would get across where no wire was meant."""
        found: dict[Point, list[tuple[Endpoint, Part | None]]] = {}
        ends = [(port, part) for part in self.parts for port in part.ports.values()]
        for end, part in [*ends, *((pin, None) for pin in self.pins.values())]:
            source = self._drivers[end].source if end in self._drivers else end
            for near in [end.at, *around(end.at)]:
                for other, owner in found.get(near, []):
                    # The ports of one element are its own matter.
                    if part is not None and owner is part:
                        continue
                    if source is not (self._drivers[other].source if other in self._drivers else other):
                        raise CollisionError(
                            f'{other.name} and {end.name} touch at {other.at} and {end.at}, but nothing connects them; '
                            f'move them apart'
                        )
            found.setdefault(end.at, []).append((end, part))

    def _lights(self) -> dict[str, Light]:
        """The ones of all the parts, in their places."""
        found: dict[str, Light] = {}
        visible = self.visible
        for part in self.parts:
            x, y = part.at
            # Slow signals keep a display lit too, although it is made for faster ones.
            apart = gcd(*(self.apart(part.ports[name]) for name in part.variant.inputs))
            for name, light in part.variant.lights.items():
                whole = '.'.join(filter(None, [visible.get(part, part.name), name]))
                found[whole] = replace(
                    light.moved(lambda point, x=x, y=y: (point[0] + x, point[1] + y)), apart=max(light.apart, apart)
                )
        return found

    def _write(self, layout: Layout, cells: Grid, at: Point) -> None:
        cells = cells.map(lambda p: (p[0] + at[0], p[1] + at[1]))
        layout.add(cells, {p for cell in cells for p in around(cell)} - cells.keys(), set())

    def _label(self, layout: Layout, widen: Callable[[int], Bounds], nets: dict[Endpoint, Net]) -> None:
        """Write the labels of elements and pins. The wires are there already, so none is in the way."""
        # The cells too close to another label, which would read as one word with it.
        taken: set[Point] = set()

        def take(cells: Grid, at: Point) -> None:
            _, _, right, bottom = cells.bounds()
            xs = range(at[0] - LABEL_SPACING, at[0] + right + LABEL_SPACING + 1)
            ys = range(at[1] - LABEL_SPACING, at[1] + bottom + LABEL_SPACING + 1)
            taken.update(product(xs, ys))

        for label in self.written:
            if isinstance(label.at, tuple):
                take(write(label.text), label.at)
        for label in self.written:
            text, at = label.text, label.at
            if isinstance(at, tuple):
                continue
            x, y = at.at
            size = (at.variant.width, at.variant.height) if isinstance(at, Part) else (1, 1)
            cells = write(text)
            blocked = layout.reserved.union(layout.cells, taken, *map(around, layout.cells))
            # There is room for all of it on each side without pins.
            limits = widen(max(cells.bounds()) + 3 + ROUTE_MARGIN)
            others: set[Point] = set()
            if isinstance(at, Endpoint):
                source = self._drivers[at].source if at in self._drivers else at
                others = layout.cells.keys() - (nets[source].steps.keys() if source in nets else {at.at})
            place = beside(cells, (x, y, x + size[0] - 1, y + size[1] - 1), limits, blocked, others)
            if not place:
                raise CircuitError(f'no room for the label {text!r} of {at.name}, give it a place')
            self._write(layout, cells, place)
            take(cells, place)
            label.place = place

    def _nets(self, paths: dict[Connection, list[Point]]) -> dict[Endpoint, Net]:
        shared: dict[Endpoint, list[list[Point]]] = {}
        for link, path in paths.items():
            shared.setdefault(link.source, []).append(path)
        return {source: Net(some) for source, some in shared.items()}

    def _others(self, layout: Layout, nets: dict[Endpoint, Net], source: Endpoint) -> Layout:
        """A copy of the layout with the wires from all the other sources."""
        layout = layout.copy()
        for other, net in nets.items():
            if other is not source:
                net.place(layout)
        return layout

    def _start(self, layout: Layout, paths: dict[Connection, list[Point]], nets: dict[Endpoint, Net]) -> None:
        """Put the electrons on the wires. One before the place where they part goes to all."""
        self._started = set()
        for link, path in paths.items():
            for step in link.electrons:
                try:
                    head, tail = nets[link.source].electron(path, step)
                except ValueError as error:
                    raise CircuitError(f'{link.name}: {error}') from None
                layout.cells |= {head: HEAD, tail: TAIL}
                for other, way in paths.items():
                    if other.source is link.source and way[step : step + 1] == [head]:
                        self._started.add((other.sink, other.delay - step))
        for sink in self._drivers:
            times = sorted(time for end, time in self._started if end is sink)
            if any(after - before < WIRE_PERIOD for before, after in pairwise(times)):
                raise CircuitError(f'{sink.name}: electrons on the wires to it are less than {WIRE_PERIOD} apart')

    def _route(self, layout: Layout, limits: list[Bounds], early: bool = False) -> dict[Connection, list[Point]]:
        """The shortest paths, within the first one of the limits that lets a wire through."""
        paths: dict[Connection, list[Point]] = {}
        nets: dict[Endpoint, Net] = {}
        others = layout.copy()
        for link in self.connections:
            net = nets.get(link.source)
            if net:
                others = self._others(layout, nets, link.source)
            start, end = link.source.at, link.sink.at
            reason = ''
            for limit in limits:
                try:
                    paths[link] = branch(others, net, end, limit, early) if net else route(others, start, end, limit)
                    break
                except RouteError as error:
                    reason = str(error)
            else:
                raise RouteError(f'{link.name}: {reason}; move the elements or the pins apart, wires cannot cross yet')
            nets[link.source] = net = Net([*(net.paths if net else []), paths[link]])
            # The next wire from another source finds all of them there.
            net.place(others)
        return paths

    def _equalize(
        self,
        ordered: list[Part],
        layout: Layout,
        paths: dict[Connection, list[Point]],
        bounds: Bounds,
        widen: Callable[[int], Bounds],
    ) -> dict[str, int]:
        """Make wires longer, so that the signals of each element meet, and return the delays."""
        times = {pin: 0 for pin in self.pins.values() if pin.source}
        nets = self._nets(paths)
        late = self._returns()
        self._loop = 0

        def arrival(sink: Endpoint) -> int:
            link = self._drivers[sink]
            link.delay = len(paths[link]) - 1
            return times[link.source] + link.delay

        def delay_by(extra: int, part: Part, name: str) -> None:
            """Make the wire to an input longer."""
            link = self._drivers[part.ports[name]]
            path = paths[link]
            blocked = obstacles(self._others(layout, nets, link.source), link.source.at, link.sink.at)
            # Only the cells after the last one that touches another wire of the same source
            # belong to this wire alone.
            shared = {p for other in paths if other.source is link.source and other is not link for p in paths[other]}
            touching = shared.union(*map(around, shared))
            own = max((i for i, point in enumerate(path) if point in touching), default=0)
            before = shared.union(path[:own]) - {path[own]}
            blocked |= before.union(*map(around, before)) | shared
            # A loop is about half as high as the steps that it adds.
            for limits in (bounds, widen(extra // 2 + 3)):
                longer = lengthen(path[own:], extra, limits, blocked)
                if longer:
                    break
            else:
                raise TimingError(
                    f'{part.name}: {name} comes {extra} too early and there is no room to '
                    f'make {link.name} longer; it needs a straight or diagonal part with '
                    f'free space beside it'
                )
            paths[link] = path[:own] + longer
            nets[link.source] = Net([some for other, some in paths.items() if other.source is link.source])
            arrival(part.ports[name])

        owners = {port: part for part in self.parts for port in part.ports.values()}
        beat = lcm(*(part.variant.period.least for part in self.parts if part.registered and part.variant.period))
        starts: dict[Part, int] = {}
        # The elements that get only what comes back in loops, and those after them. They can start any number of
        # periods later, all of a group together, until something else needs their signals at a certain time.
        free: dict[Part, set[Part]] = {}
        for part in ordered:
            inputs = [part.ports[name] for name in part.variant.inputs]
            feeders = {owners.get(self._drivers[sink].source) for sink in inputs if sink not in late}
            groups = [free[feeder] for feeder in feeders if feeder in free]
            latest = max((arrival(sink) for sink in inputs if sink not in late), default=0)
            for group in groups:
                ends = [
                    arrival(sink)
                    for sink in inputs
                    if sink not in late and owners.get(self._drivers[sink].source) in group
                ]
                wait = (latest - max(ends)) // beat * beat
                for member in group:
                    starts[member] += wait
                    for name in member.variant.outputs:
                        times[member.ports[name]] += wait
            if inputs and all(feeder in free for feeder in feeders):
                together = {part}.union(*groups)
                free |= dict.fromkeys(together, together)
            else:
                for member in set[Part]().union(*groups):
                    del free[member]
            arrivals = {name: arrival(part.ports[name]) for name in part.variant.inputs if part.ports[name] not in late}
            latest = max(arrivals.values(), default=0)
            if part.variant.clocked and part.variant.period:
                # Its clock starts in the generation 0, and the signals have to keep its time.
                latest += -latest % part.variant.period.least
            for name, time in arrivals.items():
                if time != latest:
                    delay_by(latest - time, part, name)
            starts[part] = latest
            for name, delay in part.variant.delay.items():
                times[part.ports[name]] = latest + delay
        for part in ordered:
            for name in part.variant.inputs:
                sink = part.ports[name]
                if sink not in late:
                    continue
                memory = owners[self._drivers[sink].source]
                period = memory.variant.period
                assert period
                # It may come some periods later, as the memory gives the same bit in all of them, but in time with
                # the other signals.
                behind = arrival(sink) - starts[part]
                extra = -behind if behind < 0 else -behind % period.least
                if extra:
                    delay_by(extra, part, name)
                if not memory.moving:
                    self._loop = max(self._loop, behind + extra + period.least)
        for part in {owners[self._drivers[sink].source] for sink in late}:
            # A clock of its own may be too fast. One from the outside is not known.
            ticks = max(
                (self._apart[self._drivers[part.ports[name]].source] for name in part.variant.inputs), default=0
            )
            if not part.moving and part.variant.period and part.variant.period.least < ticks < self._loop:
                raise TimingError(
                    f'{part.name} gets signals each {ticks} generations, but the way around its loop takes '
                    f'{self._loop}; it needs a slower clock or shorter wires'
                )
        self._starts = starts
        return {name: arrival(pin) for name, pin in self.pins.items() if not pin.source}


def choose(circuits: Iterable[Circuit], names: Sequence[str]) -> list[Circuit]:
    """The circuits of these names, or all of them without names, for a script that takes them as arguments."""
    circuits = list(circuits)
    known = [circuit.name for circuit in circuits]
    for name in names:
        if name not in known:
            raise CircuitError(f'no circuit {name}, there is {", ".join(known) or "none"}')
    return [circuit for circuit in circuits if not names or circuit.name in names]


@dataclass(frozen=True)
class Composite:
    """A shape made of other elements, by a function that returns a circuit with the ports of the class.

    It becomes an element as any other, with the logic() of its class in place of the ones inside. The loops inside
    may take many periods for a round, as the one of a Memory: then turn says how many.
    """

    build: Callable[[], Circuit]
    turn: int = 1

    def variant(self, inputs: list[str], outputs: list[str]) -> Variant:
        shape = settled(self.build, self.turn)
        for names, ports in ((inputs, shape.inputs), (outputs, shape.outputs)):
            if set(names) != ports.keys():
                raise ElementError(f'the circuit has the ports {list(ports)} in place of {names}')
        ports = shape.ports
        return replace(
            shape, inputs={name: ports[name] for name in inputs}, outputs={name: ports[name] for name in outputs}
        )


@cache
def settled(build: Callable[[], Circuit], turn: int = 1) -> Variant:
    """The shape of a circuit that has worked for a while, so that its first signals are right already."""
    shape = build().element.variants[0]
    if HEAD not in shape.cells.values():
        return shape
    if not shape.clocked or not shape.period:
        raise ElementError('the wires inside have electrons at the start, which logic() does not know of')
    period = shape.period.least
    # The signals from the start of the wires are at the end by then. The loops have to be where they are at the start, or
    # their bits would come at other times, so these are whole turns.
    rounds = 2 * max(shape.delay.values(), default=0) // period + 2
    cells = shape.cells.run(-(-rounds // turn) * turn * period)
    for _ in range(SETTLE_ATTEMPTS):
        later = cells.run(turn * period)
        if later == cells:
            return replace(shape, cells=cells)
        cells = later
    raise ElementError('the circuit does not settle without signals')
