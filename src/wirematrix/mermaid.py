"""Circuits as flowcharts of Mermaid, with what is connected to what and without cells."""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator, Mapping

from Pyjo.JSON import to_json

from .circuit import Circuit, Endpoint, Part
from .entity import Entity

# The shapes that Mermaid draws without their text.
WORDLESS = {'hourglass'}
# The ones of lamps, and of the data that a circuit has inside.
LAMPS = {'circle', 'dbl-circ'}
DATA = {'lean-r'}
# The ones that tell what the element is, so its name is not needed beside a label.
TELLING = LAMPS | DATA
# The colours of lamps, of data and of pins. The text has its own as well, or it would be white in a dark theme.
COLOURS = {
    'lamp': 'fill:#ffe066,stroke:#b08800,color:#000',
    'data': 'fill:#dafbe1,stroke:#4ac26b,color:#000',
    'pin': 'fill:#ddf4ff,stroke:#54aeff,color:#000',
}


def to_mermaid(entity: Entity | Circuit) -> str:
    """The diagram of a circuit, or of an element alone with its ports."""
    # The head is YAML, with the strings of JSON.
    lines = Flowchart(entity).lines() if isinstance(entity, Circuit) else alone(entity)
    head = ['---', f'title: {to_json(entity.element.name if isinstance(entity, Entity) else entity.name)}', '---']
    return '\n'.join([*head, 'flowchart LR', *(f'    {line}' for line in lines)]) + '\n'


def quoted(text: str) -> str:
    """A text that Mermaid shows as it is."""
    text = (
        text.replace('#', '#35;')
        .replace('&', '#amp;')
        .replace('\\', '#92;')
        .replace('"', '#quot;')
        .replace('<', '#lt;')
        .replace('>', '#gt;')
    )
    return f'"{text}"'


def titled(name: str, symbol: str) -> str:
    return f'{name} [{symbol}]' if symbol else name


def words(text: str) -> list[str]:
    """The words in small letters, also the ones of a name such as FlipFlopRS."""
    return [word.lower() for word in re.findall(r'[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+', text)]


def says(text: str, what: str) -> bool:
    """Whether a text has all of the other one in some of its words, as HALF ADDER 1 has HalfAdder."""
    there, wanted = words(text), ''.join(words(what))
    return any(''.join(there[i:j]) == wanted for i in range(len(there)) for j in range(i + 1, len(there) + 1))


def named(name: str, labels: list[str]) -> tuple[str, list[str]]:
    """What to call a node, and the labels that tell more than that."""
    more = [label for label in labels if not says(name, label)]
    full = next((label for label in more if says(label, name)), name)
    return full, [label for label in more if label != full]


def shaped(name: str, text: str, figure: str) -> str:
    return f'{name}@{{ shape: {figure}, label: {text} }}' if figure else f'{name}({text})'


def coloured(nodes_of: Mapping[str, Iterable[str]]) -> Iterator[str]:
    for kind, found in nodes_of.items():
        nodes = list(found)
        if nodes:
            yield f'classDef {kind} {COLOURS[kind]}'
            yield f'class {",".join(nodes)} {kind}'


def moving(arrows: Iterable[tuple[str, str, str]]) -> Iterator[str]:
    """Arrows from one node to another, with a text or without it, and a dot on them that goes as the signals do."""
    arrows = list(arrows)
    after = waves([(source, target) for source, target, _ in arrows])
    for number, (source, target, text) in enumerate(arrows, 1):
        yield f'{source} e{number}@-->{f"|{quoted(text)}|" if text else ""} {target}'
    for number, (source, _, _) in enumerate(arrows, 1):
        yield f'e{number}@{{ step: {after[source] + 1} }}'


def waves(arrows: list[tuple[str, str]]) -> dict[str, int]:
    """After how many steps each node has all of its signals, when they start where nothing comes in.

    The arrows that close a loop are not waited for.
    """
    nexts: dict[str, list[str]] = {node: [] for arrow in arrows for node in arrow}
    for source, target in arrows:
        nexts[source].append(target)
    targets = {target for _, target in arrows}
    # From the last node to the first one, and the arrows without those that lead back.
    done: list[str] = []
    forward: list[tuple[str, str]] = []
    open_: set[str] = set()

    def visit(node: str) -> None:
        open_.add(node)
        for target in nexts[node]:
            if target not in open_:
                forward.append((node, target))
                if target not in done:
                    visit(target)
        open_.remove(node)
        done.append(node)

    # A loop that nothing leads to starts at its first node.
    for node in sorted(nexts, key=targets.__contains__):
        if node not in done:
            visit(node)
    after = dict.fromkeys(nexts, 0)
    for node in reversed(done):
        for source, target in forward:
            if source == node:
                after[target] = max(after[target], after[node] + 1)
    return after


def alone(entity: Entity) -> Iterator[str]:
    inputs = {f'in{number}': port for number, port in enumerate(entity.input)}
    outputs = {f'out{number}': port for number, port in enumerate(entity.output)}
    name = ' ' if entity.figure in LAMPS else titled(entity.element.name, entity.symbol)
    yield shaped('element', quoted(name), entity.figure)
    for node, port in (inputs | outputs).items():
        yield f'{node}([{quoted(port)}])'
    yield from moving([*((node, 'element', '') for node in inputs), *(('element', node, '') for node in outputs)])
    yield from coloured(
        {
            'lamp': ['element'] if entity.figure in LAMPS else [],
            'data': ['element'] if entity.figure in DATA else [],
            'pin': inputs | outputs,
        }
    )


class Flowchart:
    """The elements as nodes, the wires as arrows between them, and the labels next to the names.

    What only leads a signal further, as a wire or a crossing, is a part of the arrow. A circuit in another one is a frame
    around its elements, and the arrows go through it.
    """

    def __init__(self, circuit: Circuit) -> None:
        self.circuit = circuit
        # Each port with its element and its name there.
        self.ports: dict[Endpoint, tuple[Part, str]] = {}
        # What drives each port and pin.
        self.drivers: dict[Endpoint, Endpoint] = {}
        # The place of each nested circuit in the one around it.
        self.frames: dict[Circuit, Part] = {}
        self.ids: dict[Part | Endpoint, str] = {}
        # The labels of each element and pin.
        self.labels: dict[Part | Endpoint, list[str]] = {}
        self._collect(circuit)

    def _collect(self, circuit: Circuit) -> None:
        self.drivers |= {link.sink: link.source for link in circuit.connections}
        for part in circuit.parts:
            self.ports |= {port: (part, name) for name, port in part.ports.items()}
            self._name(part, part.entity.name if isinstance(part.entity, Circuit) else part.entity.element.name)
            if isinstance(part.entity, Circuit):
                self.frames[part.entity] = part
                self._collect(part.entity)
        for text, at in circuit.labels:
            if isinstance(at, Endpoint) and at in self.ports:
                at = self.ports[at][0]
            self.labels.setdefault(at, []).append(' '.join(text.split()))
        if circuit is self.circuit:
            for name, pin in circuit.pins.items():
                self._name(pin, name)

    def _name(self, what: Part | Endpoint, name: str) -> None:
        base = re.sub(r'\W', '_', name, flags=re.ASCII)
        # The words of the language, such as end, are in small letters.
        if base == base.lower():
            base = f'{base}_'
        taken = set(self.ids.values())
        numbered = (f'{base}_{number}' for number in range(2, len(taken) + 3))
        self.ids[what] = next(name for name in (base, *numbered) if name not in taken)

    def _text(self, what: Part | Endpoint, name: str) -> str:
        """The name of a node, its symbol, and its labels in brackets, or the labels alone when its shape is enough."""
        labels = self.labels.get(what, [])
        if isinstance(what, Part) and self._figured(what, TELLING):
            # A lamp needs no name either. Without any text Mermaid would show the identifier.
            return quoted(', '.join(labels) or (' ' if self._figured(what, LAMPS) else name))
        symbol = what.entity.symbol if isinstance(what, Part) and isinstance(what.entity, Entity) else ''
        full, more = named(name, labels)
        return quoted(' '.join([titled(full, symbol), *(f'({label})' for label in more)]))

    def _figured(self, part: Part, figures: set[str]) -> bool:
        return isinstance(part.entity, Entity) and part.entity.figure in figures

    def drawn(self, part: Part) -> bool:
        """Whether it does more than to lead signals further."""
        return isinstance(part.entity, Circuit) or not part.entity.output or bool(self.own(part))

    def own(self, part: Part) -> list[str]:
        """The outputs that are not only a signal of an input that goes on."""
        assert isinstance(part.entity, Entity)
        return [name for name in part.entity.output if name not in part.entity.passes]

    def source(self, sink: Endpoint) -> Endpoint | None:
        """Where the signal really comes from: an output of an element, or an input of the whole circuit."""
        at = self.drivers.get(sink)
        seen: set[Endpoint] = set()
        while at and at not in seen:
            seen.add(at)
            if at in self.ports:
                part, name = self.ports[at]
                if isinstance(part.entity, Circuit):
                    at = self.drivers.get(part.entity.pins[name])
                elif name in part.entity.passes:
                    at = self.drivers.get(part.ports[part.entity.passes[name]])
                else:
                    return at
            elif at.circuit in self.frames:
                at = self.drivers.get(self.frames[at.circuit].ports[at.name])
            else:
                return at
        return None

    def lines(self) -> Iterator[str]:
        yield from self._pins(source=True)
        yield from self._nodes(self.circuit)
        yield from self._pins(source=False)
        yield from moving(self._arrows())
        parts = [what for what in self.ids if isinstance(what, Part)]
        yield from coloured(
            {
                'lamp': (self.ids[part] for part in parts if self._figured(part, LAMPS)),
                'data': (self.ids[part] for part in parts if self._figured(part, DATA)),
                'pin': (self.ids[pin] for pin in self.circuit.pins.values()),
            }
        )

    def _pins(self, source: bool) -> Iterator[str]:
        for name, pin in self.circuit.pins.items():
            if pin.source == source:
                yield f'{self.ids[pin]}([{self._text(pin, name)}])'

    def _nodes(self, circuit: Circuit) -> Iterator[str]:
        for part in circuit.parts:
            if isinstance(part.entity, Circuit):
                yield f'subgraph {self.ids[part]}[{self._text(part, part.entity.name)}]'
                yield from (f'    {line}' for line in self._nodes(part.entity))
                yield 'end'
            elif self.drawn(part):
                name, figure = part.entity.role, part.entity.figure
                # A label is worth more than the shape, unless it only repeats the name.
                if figure in WORDLESS and named(name, self.labels.get(part, [])) != (name, []):
                    figure = ''
                yield shaped(self.ids[part], self._text(part, name), figure)

    def _arrows(self) -> Iterator[tuple[str, str, str]]:
        sinks = [pin for pin in self.circuit.pins.values() if not pin.source]
        for port, (part, name) in self.ports.items():
            if isinstance(part.entity, Entity) and self.drawn(part) and name in part.entity.input:
                sinks.append(port)
        for sink in sinks:
            source = self.source(sink)
            if source:
                yield self._node(source), self._node(sink), self._between(source, sink)

    def _node(self, end: Endpoint) -> str:
        return self.ids[self.ports[end][0] if end in self.ports else end]

    def _between(self, source: Endpoint, sink: Endpoint) -> str:
        """The names of the ports, where there is more than one to choose from."""
        names: list[str] = []
        if source in self.ports:
            part, name = self.ports[source]
            names.append(f'{name} →' if len(self.own(part)) > 1 else '')
        if sink in self.ports:
            part, name = self.ports[sink]
            names.append(name if len(part.entity.input) > 1 else '')
        return ' '.join(filter(None, names))
