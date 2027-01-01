"""What an element or a circuit is made of, in numbers, for `wireworld check --info`."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator

from .circuit import Circuit, Endpoint, Part
from .element import Variant
from .entity import Entity
from .font import write
from .grid import HEAD
from .simulation import Simulation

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


def describe_shape(shape: Variant) -> list[tuple[str, str]]:
    area = shape.width * shape.height
    heads = sum(state == HEAD for state in shape.cells.values())
    return [
        (
            'size',
            f'{shape.width}x{shape.height}, {number(len(shape.cells), "cell")}, {len(shape.cells) / area:.0%} full',
        ),
        ('electrons', f'{heads} at the start'),
        ('inputs', ', '.join(shape.inputs) or 'none'),
        ('outputs', ', '.join(f'{name} after {delay}' for name, delay in shape.delay.items()) or 'none'),
    ]


def describe_period(shape: Variant) -> str:
    period = shape.period
    if period is None:
        return 'any, it is only wires'
    if shape.clocked:
        return f'{period} generations from one signal to the next one, with a clock or a memory inside'
    most = '' if period.exact else ' or more' if period.most is None else f' to {period.most}'
    return f'{period.least}{most} generations from one signal to the next one'


def count_all(parts: list[Part], attribute: str) -> list[tuple[int, int]]:
    """The values of such an attribute of the elements, and how many of them have each one."""
    values = Counter(
        getattr(part.entity.instance, attribute, None) for part in parts if isinstance(part.entity, Entity)
    )
    return sorted((value, count) for value, count in values.items() if value)


def describe_circuit(circuit: Circuit) -> list[tuple[str, str]]:
    shape = circuit.element.variants[0]
    rows = describe_shape(shape)
    parts, inside = elements(circuit), list(circuits(circuit))[1:]
    paces = technology(circuit)
    if shape.clocked and paces:
        also = f', slower ones {", ".join(map(str, paces[1:]))}' if paces[1:] else ''
        rows.append(('technology', f'{paces[0]} generations from one signal to the next one{also}'))
    else:
        rows.append(('technology', describe_period(shape)))
    for ticks, count in count_all(parts, 'ticks'):
        pace = next((pace for pace in paces if ticks % pace == 0), ticks)
        signals = f', the time of {ticks // pace} signals' if ticks > pace else ''
        rows.append(('clock', f'a tick each {ticks} generations{signals}{f", in {count} clocks" if count > 1 else ""}'))
    after: dict[str, int] = {}
    if shape.inputs and shape.outputs:
        rows.append(('answer', f'{max(shape.delay.values())} generations from the inputs to the last output'))
    elif not shape.inputs and count_all(parts, 'ticks'):
        after = answers(circuit)
    if after:
        each = ', '.join(f'{name} {time}' for name, time in sorted(after.items(), key=lambda item: item[1]))
        rows.append(('answer', f'{each} generations after a tick at the latest, in the first {TICKS} ticks'))
    for turn, count in count_all(parts, 'round'):
        rows.append(('memory', f'a round of {turn} generations{f", in {count} loops" if count > 1 else ""}'))
    if circuit.loop:
        rows.append(('feedback', f'{circuit.loop} generations in the longest loop, ticks cannot be closer'))
    nested = Counter(one.name for one in inside)
    if nested:
        names = ', '.join(name if count == 1 else f'{count} {name}' for name, count in nested.items())
        rows.append(('circuits', f'{len(inside)} nested: {names}'))
    kinds = Counter(part.entity.element.name for part in parts)
    sizes: Counter[str] = Counter()
    for part in parts:
        sizes[part.entity.element.name] += len(part.variant.cells)
    rows.append(('elements', f'{len(parts)}, with {number(sum(sizes.values()), "cell")}'))
    rows += [('', f'{count:>4} {name}, {number(sizes[name], "cell")}') for name, count in kinds.most_common()]
    everything = [circuit, *inside]
    joined = sum(len(one.connections) for one in everything)
    rows.append(('wires', f'{joined}, with {number(sum(map(wires, everything)), "cell")}'))
    labels = sum(len(one.texts) for one in everything)
    if labels:
        rows.append(('labels', f'{labels}, with {number(sum(map(letters, everything)), "cell")}'))
    return rows


def describe(entity: Entity | Circuit, variant: int = 0) -> str:
    """A few lines about a circuit, or about a shape of an element."""
    if isinstance(entity, Circuit):
        rows = describe_circuit(entity)
    else:
        shape = entity.element.variants[variant]
        rows = [*describe_shape(shape), ('technology', describe_period(shape))]
    return '\n'.join(f'      {name:<12}{value}' for name, value in rows)
