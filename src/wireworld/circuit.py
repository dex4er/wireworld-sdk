"""Circuits: elements placed by hand and joined by wires that are routed here."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any

from .element import DIRECTIONS, Element, Port, Variant
from .entity import Entity, Signals
from .grid import CONDUCTOR, Grid, Layout, Point
from .simulation import Simulation
from .wire import WIRE_PERIOD, RouteError, Wire, route


class CircuitError(ValueError):
    pass


class TimingError(CircuitError):
    pass


@dataclass(eq=False)
class Endpoint:
    """One end of a connection: a port of a placed element, or a pin of the circuit."""

    circuit: Circuit
    name: str
    at: Point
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
        return f"{self.source.name} >> {self.sink.name}"

    @property
    def electrons(self) -> tuple[int, ...]:
        """The electrons at the start, each one as its number of steps after the source."""
        return self._electrons

    @electrons.setter
    def electrons(self, steps: Iterable[int]) -> None:
        electrons = sorted(set(steps))
        for before, after in zip([1 - WIRE_PERIOD, *electrons], electrons):
            if after - before < WIRE_PERIOD:
                raise CircuitError(
                    f"{self.name}: electrons have to be on steps from 1, {WIRE_PERIOD} apart"
                )
        self.source.circuit.changed()
        self._electrons = tuple(electrons)

    def put(self, *steps: int) -> Connection:
        """Add electrons to the start of the wire."""
        self.electrons = (*self.electrons, *steps)
        return self


@dataclass(eq=False)
class Part:
    """An element placed in a circuit, with its ports as attributes."""

    name: str
    entity: Entity | Circuit
    variant: Variant
    at: Point
    ports: dict[str, Endpoint] = field(default_factory=dict)

    def __getattr__(self, name: str) -> Endpoint:
        try:
            return self.__dict__["ports"][name]
        except KeyError:
            raise AttributeError(f"no such port: {name}") from None


class Circuit:
    """A circuit has the interface of an Entity: element, input, output and logic()."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.input = Signals(SimpleNamespace(), ())
        self.output = Signals(SimpleNamespace(), ())
        self.parts: list[Part] = []
        self.pins: dict[str, Endpoint] = {}
        self._facings: dict[Endpoint, Point] = {}
        self._drivers: dict[Endpoint, Connection] = {}
        self._element: Element | None = None
        self._placed = False

    @property
    def connections(self) -> list[Connection]:
        return list(self._drivers.values())

    def changed(self) -> None:
        if self._placed:
            raise CircuitError(f"{self.name} is a part of another circuit, it cannot change now")
        self._element = None

    def add(self, what: Any, at: Point, orientation: str = "r0", variant: int = 0) -> Part:
        """Place an element, given by its class, or a circuit, with the top left corner of its diagram at."""
        # A circuit has the interface of an entity already.
        entity = what if isinstance(what, Entity | Circuit) else Entity(what)
        if any(part.entity is entity for part in self.parts) or getattr(entity, "_placed", False):
            raise CircuitError(f"{entity.element.name} is placed already, add another object")
        shape = entity.element.variants[variant].oriented(orientation)
        same = sum(part.entity.element.name == entity.element.name for part in self.parts)
        name = entity.element.name + (f"-{same + 1}" if same else "")
        part = Part(name, entity, shape, at)
        for port in shape.ports.values():
            place = (at[0] + port.at[0], at[1] + port.at[1])
            source = port.name in shape.outputs
            part.ports[port.name] = Endpoint(self, f"{name}.{port.name}", place, source)
        self.changed()
        self.parts.append(part)
        if isinstance(entity, Circuit):
            entity._placed = True
        return part

    def add_input(self, name: str, at: Point, facing: str = "W") -> Endpoint:
        """A pin for the signals from the outside, whose wire comes from the side of facing."""
        self.input.declare(name)
        return self._add_pin(name, at, facing, source=True)

    def add_output(self, name: str, at: Point, facing: str = "E") -> Endpoint:
        self.output.declare(name)
        return self._add_pin(name, at, facing, source=False)

    def _add_pin(self, name: str, at: Point, facing: str, source: bool) -> Endpoint:
        self.changed()
        if name in self.pins:
            raise CircuitError(f"there is a pin {name} already")
        pin = Endpoint(self, name, at, source)
        self.pins[name] = pin
        self._facings[pin] = DIRECTIONS[facing]
        return pin

    def connect(self, source: Endpoint, sink: Endpoint) -> Connection:
        if source.circuit is not self or sink.circuit is not self:
            raise CircuitError(f"{source.name} and {sink.name} are of different circuits")
        if not source.source or sink.source:
            raise CircuitError(f"{source.name} >> {sink.name}: signals go from an output to an input")
        used = {end for link in self.connections for end in (link.source, link.sink)}
        for end in (source, sink):
            if end in used:
                raise CircuitError(f"{end.name} is connected already, one port takes one wire")
        self.changed()
        self._drivers[sink] = Connection(source, sink)
        return self._drivers[sink]

    def _ordered(self) -> list[Part]:
        """The parts from the inputs to the outputs, each one after those that drive it."""
        sinks = [p.ports[name] for p in self.parts for name in p.variant.inputs]
        sinks += [pin for pin in self.pins.values() if not pin.source]
        loose = [sink.name for sink in sinks if sink not in self._drivers]
        if loose:
            raise CircuitError(f"not connected: {', '.join(loose)}")
        known = {pin for pin in self.pins.values() if pin.source}
        waiting, ordered = list(self.parts), []
        while waiting:
            ready = [
                part
                for part in waiting
                if all(self._drivers[part.ports[name]].source in known for name in part.variant.inputs)
            ]
            if not ready:
                names = ", ".join(part.name for part in waiting)
                raise CircuitError(f"feedback loops are not supported yet: {names}")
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
        layout = Layout()
        for part in self.parts:
            layout.place(part.variant, *part.at)
        for pin, (dx, dy) in self._facings.items():
            # The cells beside the pin keep its wires, inside and outside, apart from others.
            x, y = pin.at
            layout.add(Grid({pin.at: CONDUCTOR}), {(x + dy, y + dx), (x - dy, y - dx)}, {pin.at})
        x0, y0, x1, y1 = layout.bounds()
        edges = {(-1, 0): (0, x0), (1, 0): (0, x1), (0, -1): (1, y0), (0, 1): (1, y1)}
        for pin, facing in self._facings.items():
            axis, edge = edges[facing]
            if pin.at[axis] != edge:
                raise CircuitError(
                    f"pin {pin.name} at {pin.at} has to be on the edge of the circuit, "
                    f"at {'xy'[axis]}={edge}, or its wire outside would run into it"
                )
        # The wires stay within the bounds, so the pins stay on the edge.
        for link in self.connections:
            try:
                path = route(layout, link.source.at, link.sink.at)
            except RouteError as error:
                raise RouteError(
                    f"{link.name}: {error}; move the elements or the pins "
                    f"apart, wires cannot cross yet"
                ) from None
            try:
                wire = Wire(path, link.electrons)
            except ValueError as error:
                raise CircuitError(f"{link.name}: {error}") from None
            shape = wire.element.variants[0]
            layout.place(shape, *wire.at)
            link.delay = shape.delay["Y"]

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
            reserved=frozenset(map(move, layout.reserved)),
            inputs=ports(True),
            outputs=ports(False),
            delay=self._timing(ordered),
            period=max([WIRE_PERIOD, *(part.variant.period or 0 for part in self.parts)]),
        )

    def _timing(self, ordered: list[Part]) -> dict[str, int]:
        """The delay of each output, after a check that the signals of each element meet."""
        times = {pin: 0 for pin in self.pins.values() if pin.source}

        def arrival(sink: Endpoint) -> int:
            link = self._drivers[sink]
            return times[link.source] + link.delay

        for part in ordered:
            arrivals = {name: arrival(part.ports[name]) for name in part.variant.inputs}
            latest = max(arrivals.values(), default=0)
            late = [
                f"{name} comes {latest - time} too early"
                for name, time in arrivals.items()
                if time != latest
            ]
            if late:
                raise TimingError(
                    f"{part.name}: signals have to come in the same generation, "
                    f"{', '.join(late)}; make its way longer"
                )
            for name, delay in part.variant.delay.items():
                times[part.ports[name]] = latest + delay
        return {name: arrival(pin) for name, pin in self.pins.items() if not pin.source}
