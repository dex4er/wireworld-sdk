"""What an element or a circuit is made of, in numbers, for `wirematrix info`."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from .circuit import Circuit, Endpoint, Part
from .element import Variant
from .entity import Entity
from .font import write
from .grid import HEAD
from .simulation import Simulation
from .verilog import needed
from .wire import around

# After how many ticks the clocks are stopped, each time anew, and how long it takes then until nothing can be on its way any more.
TICKS = 8
PATIENCE = 8000


def number(count: int, what: str) -> str:
    return f'{count} {what}{"" if count == 1 else "s"}'


def circuits(circuit: Circuit) -> Iterator[Circuit]:
    """The circuit and all the ones in it."""
    yield circuit
    for part in circuit.parts:
        if isinstance(part.entity, Circuit):
            yield from circuits(part.entity)


def elements(circuit: Circuit) -> list[Part]:
    """All the elements, also the ones in nested circuits."""
    return [part for one in circuits(circuit) for part in one.parts if isinstance(part.entity, Entity)]


def letters(circuit: Circuit) -> int:
    """The cells of the labels."""
    return sum(len(write(text)) for text in circuit.texts)


def wires(circuit: Circuit) -> int:
    """The cells that belong to no element and to no label. A port is a cell of its element."""
    taken = {(part.at[0] + x, part.at[1] + y) for part in circuit.parts for x, y in part.variant.cells}
    return len(circuit.element.variants[0].cells) - len(taken) - letters(circuit)


def technology(circuit: Circuit) -> list[int]:
    """How many generations apart the signals are that elements with outputs get, the fastest ones first.

    What only shines, as the bars of a display, gets more signals than there is need for, to be brighter.
    """
    assert circuit.element
    return sorted(
        {
            one.apart(part.ports[name])
            for one in circuits(circuit)
            for part in one.parts
            if isinstance(part.entity, Entity) and part.variant.outputs
            for name in part.variant.inputs
        }
    )


class Stopped(Simulation):
    """A circuit whose clocks stop after a number of ticks, so that one can see what the last one of them has changed."""

    def __init__(self, circuit: Circuit, ticks: int) -> None:
        self.left = ticks
        # When the last tick was.
        self.last = 0
        self.clocks: set[Endpoint] = set()
        # The signals that come to what can be seen and to the outputs, and how far apart they are.
        self.came: dict[Endpoint, set[int]] = {}
        self.kinds: dict[Endpoint, tuple[str, int]] = {}
        for one in circuits(circuit):
            for part in one.parts:
                if not isinstance(part.entity, Entity):
                    continue
                if hasattr(part.entity.instance, 'ticks'):
                    self.clocks |= {part.ports[name] for name in part.variant.outputs}
                if part.entity.shows is not None:
                    for name in part.variant.inputs:
                        self.kinds[part.ports[name]] = part.entity.element.name, one.apart(part.ports[name])
        for name, pin in circuit.pins.items():
            if not pin.source:
                self.kinds[pin] = name, circuit.apart(pin)
        super().__init__(circuit)

    def _emit(self, source: Endpoint, time: int) -> None:
        if source in self.clocks:
            if not self.left:
                return
            self.left -= 1
            self.last = time
        super()._emit(source, time)

    def _deliver(self, sink: Endpoint, time: int) -> None:
        if sink in self.kinds:
            self.came.setdefault(sink, set()).add(time)
        super()._deliver(sink, time)

    def settled(self) -> dict[str, int]:
        """How long after the last tick something changed for the last time, by its name, when it comes to rest at all."""
        while self.left:
            self.run(1000)
        end = self.last + PATIENCE
        self.run(max(0, end - self.time))
        found: dict[str, int] = {}
        for sink, times in self.came.items():
            name, apart = self.kinds[sink]
            changes = [time for time in times if time <= end and time - apart not in times]
            changes += [time + apart for time in times if time + apart <= end and time + apart not in times]
            found[name] = max(found.get(name, 0), max(changes, default=0) - self.last)
        return {name: time for name, time in found.items() if 0 < time < PATIENCE // 2}


def answers(circuit: Circuit) -> dict[str, int]:
    """How long it takes at most from a tick to what can be seen and to the outputs, in the first ticks."""
    assert circuit.element  # compiled, so the distances of the signals are known
    found: dict[str, int] = {}
    for ticks in range(1, TICKS + 1):
        for name, time in Stopped(circuit, ticks).settled().items():
            found[name] = max(found.get(name, 0), time)
    return found


@dataclass(frozen=True)
class Size:
    width: int
    height: int
    cells: int


@dataclass(frozen=True)
class Neighbours:
    """How many cells have so many others around."""

    neighbours: int
    cells: int


@dataclass(frozen=True)
class Signals:
    """How many generations apart they come. Without most, they can be as rare as one likes."""

    least: int
    most: int | None


@dataclass(frozen=True)
class Ticks:
    """Clocks of one kind: the generations from a tick to the next one, and how many signals would fit into them."""

    ticks: int
    signals: int
    count: int


@dataclass(frozen=True)
class Loops:
    """Memories of one kind: the generations of a round."""

    round: int
    count: int


@dataclass(frozen=True)
class Amount:
    count: int
    cells: int


@dataclass(frozen=True)
class Capacity:
    """The bits that are kept, whether they are 0 or 1, and how many of them never change."""

    bits: int
    constant: int


@dataclass(frozen=True)
class Info:
    """The numbers of a shape of an element. The names of the fields are the ones of --json and --yaml."""

    name: str
    # The place in shapes, none for a circuit.
    variant: int | None
    size: Size
    # The fewest ones first. Labels and cells that only shine are left out.
    neighbours: list[Neighbours]
    # Heads at the start.
    electrons: int
    inputs: list[str]
    # How long after the inputs each one comes.
    outputs: dict[str, int]
    # None when there are only wires.
    period: Signals | None
    # Whether there is a clock or a memory inside.
    clocked: bool
    capacity: Capacity


@dataclass(frozen=True)
class CircuitInfo(Info):
    # How far apart the signals in it are, the fastest ones first.
    technology: list[int]
    clocks: list[Ticks]
    # How long after a tick something changes at the latest, when it runs by itself.
    answer: dict[str, int]
    memories: list[Loops]
    # The longest loop, none without any.
    feedback: int | None
    # How many there are of each name.
    circuits: dict[str, int]
    elements: dict[str, Amount]
    wires: Amount
    labels: Amount


def measure_capacity(entities: Iterable[Entity]) -> Capacity:
    """All their bits together. Signals that are only on their way through wires and gates do not count."""
    changing = constant = 0
    for entity in entities:
        changing += entity.capacity
        constant += entity.constant
    return Capacity(changing + constant, constant)


def count_neighbours(shape: Variant) -> list[Neighbours]:
    """In a wire each cell has two, and more of them where wires part and in gates, so this tells how complex the pattern is."""
    cells = {*needed(shape)}
    return [Neighbours(*pair) for pair in sorted(Counter(len(around(cell) & cells) for cell in cells).items())]


def measure_shape(name: str, variant: int | None, shape: Variant, capacity: Capacity) -> Info:
    return Info(
        name=name,
        variant=variant,
        size=Size(shape.width, shape.height, len(shape.cells)),
        neighbours=count_neighbours(shape),
        electrons=sum(state == HEAD for state in shape.cells.values()),
        inputs=list(shape.inputs),
        outputs=dict(shape.delay),
        period=Signals(shape.period.least, shape.period.most) if shape.period else None,
        clocked=shape.clocked,
        capacity=capacity,
    )


def count_all(parts: list[Part], attribute: str) -> list[tuple[int, int]]:
    """The values of such an attribute of the elements, and how many of them have each one."""
    values = Counter(
        getattr(part.entity.instance, attribute, None) for part in parts if isinstance(part.entity, Entity)
    )
    return sorted((value, count) for value, count in values.items() if value)


def measure_circuit(circuit: Circuit) -> CircuitInfo:
    shape = circuit.element.variants[0]
    everything = list(circuits(circuit))
    parts = elements(circuit)
    paces = technology(circuit)
    clocks = [
        Ticks(ticks, ticks // next((pace for pace in paces if ticks % pace == 0), ticks), count)
        for ticks, count in count_all(parts, 'ticks')
    ]
    kinds = Counter(part.entity.element.name for part in parts)
    sizes: Counter[str] = Counter()
    for part in parts:
        sizes[part.entity.element.name] += len(part.variant.cells)
    capacity = measure_capacity(part.entity for part in parts if isinstance(part.entity, Entity))
    return CircuitInfo(
        **vars(measure_shape(circuit.name, None, shape, capacity)),
        technology=paces,
        clocks=clocks,
        answer=dict(sorted(answers(circuit).items(), key=lambda item: item[1])) if clocks and not shape.inputs else {},
        memories=[Loops(turn, count) for turn, count in count_all(parts, 'round')],
        feedback=circuit.loop or None,
        circuits=dict(Counter(one.name for one in everything[1:])),
        elements={name: Amount(count, sizes[name]) for name, count in kinds.most_common()},
        wires=Amount(sum(len(one.connections) for one in everything), sum(map(wires, everything))),
        labels=Amount(sum(len(one.texts) for one in everything), sum(map(letters, everything))),
    )


def measure(entity: Entity | Circuit, variant: int = 0) -> Info:
    """The numbers of a circuit, a CircuitInfo, or of a shape of an element."""
    if isinstance(entity, Circuit):
        return measure_circuit(entity)
    return measure_shape(entity.element.name, variant, entity.element.variants[variant], measure_capacity([entity]))


def write_period(info: Info) -> str:
    if info.period is None:
        return 'any, it is only wires'
    least, most = info.period.least, info.period.most
    span = f'{least} or more' if most is None else f'{least}' if most == least else f'{least} to {most}'
    clock = ', with a clock or a memory inside' if info.clocked else ''
    return f'{span} generations from one signal to the next one{clock}'


def write_neighbours(neighbours: list[Neighbours]) -> str:
    first, *others = neighbours
    each = [f'{number(first.cells, "cell")} with {first.neighbours}']
    each += [f'{one.cells} with {one.neighbours}' for one in others]
    many = sum(one.cells for one in neighbours if one.neighbours > 2)
    return f'{", ".join(each)}, {many / sum(one.cells for one in neighbours):.0%} with 3 or more'


def write_capacity(capacity: Capacity) -> str:
    bits, constant = capacity.bits, capacity.constant
    which = '' if not constant else ', constant' if constant == bits else f', {constant} of them constant'
    return f'{number(bits, "bit")}{which}'


def write_circuit(info: CircuitInfo) -> Iterator[tuple[str, str]]:
    """The rows that only a circuit has."""
    for clock in info.clocks:
        signals = f', the time of {clock.signals} signals' if clock.signals > 1 else ''
        several = f', in {clock.count} clocks' if clock.count > 1 else ''
        yield 'clock', f'a tick each {clock.ticks} generations{signals}{several}'
    if info.inputs and info.outputs:
        yield 'answer', f'{max(info.outputs.values())} generations from the inputs to the last output'
    if info.answer:
        each = ', '.join(f'{name} {time}' for name, time in info.answer.items())
        yield 'answer', f'{each} generations after a tick at the latest, in the first {TICKS} ticks'
    for memory in info.memories:
        several = f', in {memory.count} loops' if memory.count > 1 else ''
        yield 'memory', f'a round of {memory.round} generations{several}'
    if info.feedback:
        yield 'feedback', f'{info.feedback} generations in the longest loop, ticks cannot be closer'
    if info.circuits:
        names = ', '.join(name if count == 1 else f'{count} {name}' for name, count in info.circuits.items())
        yield 'circuits', f'{sum(info.circuits.values())} nested: {names}'
    amounts = info.elements.values()
    cells = number(sum(one.cells for one in amounts), 'cell')
    yield 'elements', f'{sum(one.count for one in amounts)}, with {cells}'
    for name, amount in info.elements.items():
        yield '', f'{amount.count:>4} {name}, {number(amount.cells, "cell")}'
    yield 'wires', f'{info.wires.count}, with {number(info.wires.cells, "cell")}'
    if info.labels.count:
        yield 'labels', f'{info.labels.count}, with {number(info.labels.cells, "cell")}'


def write_info(info: Info) -> str:
    """A few lines to read, with the name above them."""
    size = info.size
    full = size.cells / (size.width * size.height)
    rows = [
        ('size', f'{size.width}x{size.height}, {number(size.cells, "cell")}, {full:.0%} full'),
        *([('neighbours', write_neighbours(info.neighbours))] if info.neighbours else []),
        ('electrons', f'{info.electrons} at the start'),
        ('inputs', ', '.join(info.inputs) or 'none'),
        ('outputs', ', '.join(f'{name} after {delay}' for name, delay in info.outputs.items()) or 'none'),
    ]
    if info.capacity.bits:
        rows.append(('capacity', write_capacity(info.capacity)))
    made_for = write_period(info)
    if isinstance(info, CircuitInfo):
        if info.clocked and info.technology:
            fast, *slow = info.technology
            also = f', slower ones {", ".join(map(str, slow))}' if slow else ''
            made_for = f'{fast} generations from one signal to the next one{also}'
        rows += [('technology', made_for), *write_circuit(info)]
    else:
        rows.append(('technology', made_for))
    title = info.name if info.variant is None else f'{info.name} variant {info.variant}'
    return '\n'.join([title, *(f'  {name:<12}{value}' for name, value in rows)])
