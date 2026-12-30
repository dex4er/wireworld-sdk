"""Circuits: elements placed by hand and joined by wires that are routed here."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, field, replace
from functools import cache
from itertools import pairwise, product
from math import gcd, lcm
from types import SimpleNamespace

from .element import DIRECTIONS, Element, ElementError, Period, Port, Variant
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

    def move(self, at: Point) -> None:
        self.place = at
        for name, port in self.variant.ports.items():
            self.ports[name].place = (at[0] + port.at[0], at[1] + port.at[1])

    def __getattr__(self, name: str) -> Endpoint:
        try:
            return self.__dict__['ports'][name]
        except KeyError:
            raise AttributeError(f'no such port: {name}') from None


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
        self._labels: list[tuple[str, Point | Part | Endpoint]] = []
        self._drivers: dict[Endpoint, Connection] = {}
        # The first signals from the electrons on the wires, by sink and generation.
        self._started: set[tuple[Endpoint, int]] = set()
        self._element: Element | None = None
        self._placed = False

    @property
    def connections(self) -> list[Connection]:
        return list(self._drivers.values())

    @property
    def started(self) -> set[tuple[Endpoint, int]]:
        """Where the electrons on the wires get to, and when, once the circuit is compiled."""
        return self._started

    def changed(self) -> None:
        if self._placed:
            raise CircuitError(f'{self.name} is a part of another circuit, it cannot change now')
        self._element = None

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
        part = Part(name, entity, shapes, shape, fresh=entity.copy() if isinstance(entity, Entity) else None)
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
        pin = Endpoint(self, name, at, source)
        self.pins[name] = pin
        self._facings[pin] = DIRECTIONS[facing]
        if at is None:
            self._loose.append(pin)
        return pin

    def add_label(self, text: str, at: Point | Part | Endpoint) -> None:
        """Write a text at its top left corner, or in a free place near an element, a port or a pin."""
        if not write(text):
            raise ValueError('a label needs letters')
        if isinstance(at, Part | Endpoint):
            known = at in self.parts if isinstance(at, Part) else at.circuit is self
            if not known:
                raise CircuitError(f'{at.name} is of a different circuit')
        self.changed()
        self._labels.append((text, at))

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

    def _ordered(self) -> list[Part]:
        """The parts from the inputs to the outputs, each one after those that drive it."""
        sinks = [p.ports[name] for p in self.parts for name in p.variant.inputs]
        sinks += [pin for pin in self.pins.values() if not pin.source]
        loose = [sink.name for sink in sinks if sink not in self._drivers]
        if loose:
            raise CircuitError(f'not connected: {", ".join(loose)}')
        known = {pin for pin in self.pins.values() if pin.source}
        waiting = list(self.parts)
        ordered: list[Part] = []
        while waiting:
            ready = [
                part
                for part in waiting
                if all(self._drivers[part.ports[name]].source in known for name in part.variant.inputs)
            ]
            if not ready:
                names = ', '.join(part.name for part in waiting)
                raise CircuitError(f'feedback loops are not supported yet: {names}')
            for part in ready:
                waiting.remove(part)
                known |= {part.ports[name] for name in part.variant.outputs}
            ordered += ready
        return ordered

    def logic(self) -> None:
        values = {pin: self.input[name] for name, pin in self.pins.items() if pin.source}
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
        apart = {self.pins[name]: every for name, every in inputs.items()}
        for part in self._ordered():
            given = {name: apart[self._drivers[part.ports[name]].source] for name in part.variant.inputs}
            if isinstance(part.entity, Circuit):
                # Its shape is made already.
                try:
                    given = part.entity._pace(pace, given, {})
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
                own = shape.period.least if shape.period and shape.clocked else every
                given = dict.fromkeys(shape.outputs, own)
            apart |= {part.ports[name]: given[name] for name in part.variant.outputs}
        return {name: apart[self._drivers[pin].source] for name, pin in self.pins.items() if not pin.source}

    def _compile(self) -> Variant:
        ordered = self._ordered()
        period = self._choose()
        first: ValueError | None = None
        for spots in self._arrangements(ordered):
            for part in self.parts:
                part.move(spots[part.name])
            try:
                layout = Layout()
                for part in self.parts:
                    layout.place(part.variant, *part.at)
                for text, at in self._labels:
                    if isinstance(at, tuple):
                        self._write(layout, write(text), at)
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

    def _arrangements(self, ordered: list[Part]) -> Iterable[dict[str, Point]]:
        if not self._loose_parts:
            return [{part.name: part.at for part in self.parts}]
        blocks: dict[Part, Block] = {}
        owners = {port: (part, name) for part in self.parts for name, port in part.ports.items()}
        for part in ordered:
            shape = part.variant
            at = None if part in self._loose_parts else part.at
            block = blocks[part] = Block(part.name, shape.width, shape.height, at)
            for name, port in shape.inputs.items():
                source = self._drivers[part.ports[name]].source
                if source in owners:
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
        )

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

        for text, at in self._labels:
            if isinstance(at, tuple):
                take(write(text), at)
        for text, at in self._labels:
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

        def arrival(sink: Endpoint) -> int:
            link = self._drivers[sink]
            link.delay = len(paths[link]) - 1
            return times[link.source] + link.delay

        for part in ordered:
            arrivals = {name: arrival(part.ports[name]) for name in part.variant.inputs}
            latest = max(arrivals.values(), default=0)
            if part.variant.clocked and part.variant.period:
                # Its clock starts in the generation 0, and the signals have to keep its time.
                latest += -latest % part.variant.period.least
            for name, time in arrivals.items():
                extra = latest - time
                if not extra:
                    continue
                link = self._drivers[part.ports[name]]
                path = paths[link]
                blocked = obstacles(self._others(layout, nets, link.source), link.source.at, link.sink.at)
                # Only the cells after the last one that touches another wire of the same source
                # belong to this wire alone.
                shared = {
                    p for other in paths if other.source is link.source and other is not link for p in paths[other]
                }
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
            for name, delay in part.variant.delay.items():
                times[part.ports[name]] = latest + delay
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

    It becomes an element as any other, with the logic() of its class in place of the ones inside.
    """

    build: Callable[[], Circuit]

    def variant(self, inputs: list[str], outputs: list[str]) -> Variant:
        shape = settled(self.build)
        for names, ports in ((inputs, shape.inputs), (outputs, shape.outputs)):
            if set(names) != ports.keys():
                raise ElementError(f'the circuit has the ports {list(ports)} in place of {names}')
        ports = shape.ports
        return replace(
            shape, inputs={name: ports[name] for name in inputs}, outputs={name: ports[name] for name in outputs}
        )


@cache
def settled(build: Callable[[], Circuit]) -> Variant:
    """The shape of a circuit that has worked for a while, so that its first signals are right already."""
    shape = build().element.variants[0]
    if HEAD not in shape.cells.values():
        return shape
    if not shape.clocked or not shape.period:
        raise ElementError('the wires inside have electrons at the start, which logic() does not know of')
    period = shape.period.least
    # The signals from the start of the wires are at the end by then.
    rounds = 2 * max(shape.delay.values(), default=0) // period + 2
    cells = shape.cells.run(rounds * period)
    if cells != cells.run(period):
        raise ElementError('the circuit does not settle without signals')
    return replace(shape, cells=cells)
