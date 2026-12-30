"""Circuits: elements placed by hand and joined by wires that are routed here."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from types import SimpleNamespace

from .element import DIRECTIONS, Element, Port, Variant
from .entity import Entity, Model, Signals
from .grid import CONDUCTOR, CollisionError, Grid, Layout, Point
from .placement import ORDERS, Block, Feed, Loose, arrange, placements
from .simulation import Simulation
from .wire import WIRE_PERIOD, Bounds, RouteError, Wire, lengthen, obstacles, route

# How far outside of the placed elements a wire may go around them.
ROUTE_MARGIN = 10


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
    variant: Variant
    place: Point | None = None
    ports: dict[str, Endpoint] = field(default_factory=dict[str, Endpoint])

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

    def __init__(self, name: str) -> None:
        self.name = name
        self.input = Signals(SimpleNamespace(), ())
        self.output = Signals(SimpleNamespace(), ())
        self.parts: list[Part] = []
        self.pins: dict[str, Endpoint] = {}
        self._facings: dict[Endpoint, Point] = {}
        # The pins and the elements without a place of their own.
        self._loose: list[Endpoint] = []
        self._loose_parts: list[Part] = []
        self._drivers: dict[Endpoint, Connection] = {}
        self._element: Element | None = None
        self._placed = False

    @property
    def connections(self) -> list[Connection]:
        return list(self._drivers.values())

    def changed(self) -> None:
        if self._placed:
            raise CircuitError(f'{self.name} is a part of another circuit, it cannot change now')
        self._element = None

    def add(
        self, what: Model | type[Model], at: Point | None = None, orientation: str = 'r0', variant: int = 0
    ) -> Part:
        """Place an element, given by its class or an object, or a circuit.

        The top left corner of its diagram goes to at. Without it, a place is found when the
        circuit is compiled.
        """
        # A circuit has the interface of an entity already.
        entity = what if isinstance(what, Entity | Circuit) else Entity(what)
        if any(part.entity is entity for part in self.parts) or getattr(entity, '_placed', False):
            raise CircuitError(f'{entity.element.name} is placed already, add another object')
        shape = entity.element.variants[variant].oriented(orientation)
        same = sum(part.entity.element.name == entity.element.name for part in self.parts)
        name = entity.element.name + (f'-{same + 1}' if same else '')
        part = Part(name, entity, shape)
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

    def connect(self, source: Endpoint, sink: Endpoint) -> Connection:
        if source.circuit is not self or sink.circuit is not self:
            raise CircuitError(f'{source.name} and {sink.name} are of different circuits')
        if not source.source or sink.source:
            raise CircuitError(f'{source.name} >> {sink.name}: signals go from an output to an input')
        used = {end for link in self.connections for end in (link.source, link.sink)}
        for end in (source, sink):
            if end in used:
                raise CircuitError(f'{end.name} is connected already, one port takes one wire')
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

    def _compile(self) -> Variant:
        ordered = self._ordered()
        first: ValueError | None = None
        for spots in self._arrangements(ordered):
            for part in self.parts:
                part.move(spots[part.name])
            try:
                layout = Layout()
                for part in self.parts:
                    layout.place(part.variant, *part.at)
            except CollisionError as error:
                first = first or error
                continue
            for places in self._placements(layout):
                for pin in self._loose:
                    pin.place = places[pin.name]
                try:
                    return self._build(ordered, layout.copy())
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
        ends = {link.source: link.sink for link in self.connections}
        ends |= {link.sink: link.source for link in self.connections}
        loose: list[Loose] = []
        for pin in self._loose:
            port = ends.get(pin)
            known = port if port in facings else None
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

    def _build(self, ordered: list[Part], layout: Layout) -> Variant:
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

        paths = self._route(layout, [bounds, widen(ROUTE_MARGIN)])
        delay = self._equalize(ordered, layout, paths, bounds, widen)
        for link, path in paths.items():
            try:
                wire = Wire(path, link.electrons)
            except ValueError as error:
                raise CircuitError(f'{link.name}: {error}') from None
            layout.place(wire.element.variants[0], *wire.at)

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
            period=max([WIRE_PERIOD, *(part.variant.period or 0 for part in self.parts)]),
        )

    def _route(self, layout: Layout, limits: list[Bounds]) -> dict[Connection, list[Point]]:
        """The shortest paths, within the first one of the limits that lets a wire through."""
        layout = layout.copy()
        paths: dict[Connection, list[Point]] = {}
        for link in self.connections:
            reason = ''
            for limit in limits:
                try:
                    paths[link] = route(layout, link.source.at, link.sink.at, limit)
                    break
                except RouteError as error:
                    reason = str(error)
            else:
                raise RouteError(f'{link.name}: {reason}; move the elements or the pins apart, wires cannot cross yet')
            wire = Wire(paths[link])
            layout.place(wire.element.variants[0], *wire.at)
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

        def arrival(sink: Endpoint) -> int:
            link = self._drivers[sink]
            link.delay = len(paths[link]) - 1
            return times[link.source] + link.delay

        for part in ordered:
            arrivals = {name: arrival(part.ports[name]) for name in part.variant.inputs}
            latest = max(arrivals.values(), default=0)
            for name, time in arrivals.items():
                extra = latest - time
                if not extra:
                    continue
                link = self._drivers[part.ports[name]]
                others = layout.copy()
                for other, path in paths.items():
                    if other is not link:
                        wire = Wire(path)
                        others.place(wire.element.variants[0], *wire.at)
                blocked = obstacles(others, link.source.at, link.sink.at)
                # A loop is about half as high as the steps that it adds.
                for limits in (bounds, widen(extra // 2 + 3)):
                    longer = lengthen(paths[link], extra, limits, blocked)
                    if longer:
                        break
                else:
                    raise TimingError(
                        f'{part.name}: {name} comes {extra} too early and there is no room to '
                        f'make {link.name} longer; it needs a straight part of 6 cells with '
                        f'free space beside it'
                    )
                paths[link] = longer
                arrival(part.ports[name])
            for name, delay in part.variant.delay.items():
                times[part.ports[name]] = latest + delay
        return {name: arrival(pin) for name, pin in self.pins.items() if not pin.source}
