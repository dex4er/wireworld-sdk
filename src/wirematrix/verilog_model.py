"""Circuits as Verilog, from the elements of the model: what a person would draw, without the cells of WireWorld.

A tick of the clock is a whole period. All the signals of an element meet in the same one, which is what the framework made the wires
equal for, so a wire is only a wire here. What comes back in a loop, whole periods later, needs a register for each of them.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from itertools import product
from math import gcd
from textwrap import indent

from .circuit import Circuit, Connection, Endpoint, Part
from .entity import MOST_INPUTS, Entity
from .hardware import Hardware, binary, together
from .simulation import Simulation
from .verilog import in_order, naming, no_signs

LATE = """
reg [BITS-1:0] kept;
wire [BITS:0] on_the_way = {1'b0, kept} | ({{BITS{1'b0}}, A} << LATE);
assign Y = on_the_way[0];

always @(posedge clk)
    if (reset) kept <= START;
    else kept <= on_the_way[BITS:1];
"""

HOLD = """
reg [$clog2(TICKS)-1:0] left;
assign Y = A | left != 0;

always @(posedge clk)
    if (reset) left <= 0;
    else if (A) left <= TICKS - 1;
    else if (left != 0) left <= left - 1'b1;
"""


KEEP = """
reg kept;
assign Y = tick ? A : kept;

always @(posedge clk)
    if (tick) kept <= A;
"""


def remembers(entity: Entity) -> bool:
    """Whether its logic() changes something besides its ports, tried out with all the signals."""
    ports = {*entity.input, *entity.output, 'shows'}

    def state(of: Entity) -> dict[str, object]:
        return {name: value for name, value in vars(of.instance).items() if name not in ports}

    before = state(entity)
    for signals in product((False, True), repeat=len(entity.input)):
        trial = entity.copy()
        trial.input.update(zip(trial.input, signals, strict=True))
        trial.logic()
        if state(trial) != before:
            return True
    return False


def truth_table(entity: Entity) -> str:
    """The lines for an element that has none of its own, from what its logic() gives for all the signals."""
    names = [*entity.input]
    results: dict[str, list[bool]] = {name: [] for name in entity.output}
    for number in range(2 ** len(names)):
        trial = entity.copy()
        trial.input.update({name: bool(number >> bit & 1) for bit, name in enumerate(names)})
        trial.logic()
        for name, on in trial.output.items():
            results[name].append(on)
    if not names:
        return '\n'.join(f'assign {name} = {binary(table)};' for name, table in results.items())
    return '\n'.join(
        f'wire [{len(table) - 1}:0] {name}_for = {binary(table)};\nassign {name} = {name}_for[{together(names)}];'
        for name, table in results.items()
    )


def hardware(entity: Entity, name: str) -> Hardware:
    """What the element says about itself, or what can be found out."""
    found = entity.verilog
    if found is not None:
        return Hardware(found) if isinstance(found, str) else found
    if entity.element.variants[0].lights:
        raise ValueError(f'{name} shines and has no verilog, so nobody knows when')
    if len(entity.input) > MOST_INPUTS:
        raise ValueError(f'{name} has no verilog, and too many inputs to try out all the signals')
    if remembers(entity):
        raise ValueError(f'{name} has no verilog, and its logic() remembers something')
    return Hardware(truth_table(entity))


@dataclass(frozen=True)
class Leaf:
    """An element of the circuit or of one within it."""

    name: str
    part: Part
    entity: Entity
    # The generation in which the signals of the first slot meet there.
    start: int
    # How many generations apart signals are that keep its lights on, as the simulation sees it.
    lights: dict[str, int]

    @property
    def period(self) -> int:
        return self.part.variant.period.least if self.part.variant.period else 1


class Start(Simulation):
    """The simulation of what comes before the first slot, which the chip has to begin with."""

    def __init__(self, circuit: Circuit, moments: dict[Part, int]) -> None:
        self.arrivals: dict[Endpoint, set[int]] = {}
        # The signals that are on the wires at the start.
        self.wires: dict[Endpoint, set[int]] = {}
        self._ready = False
        self._waiting = sorted(moments.items(), key=lambda item: item[1], reverse=True)
        self.states: dict[Part, Entity] = {}
        super().__init__(circuit)

    def send(self, *names: str, at: int | None = None) -> None:
        """Nothing, as the inputs are silent until the first slot."""
        self._ready = True

    def _deliver(self, sink: Endpoint, time: int) -> None:
        for known in (self.arrivals,) if self._ready else (self.arrivals, self.wires):
            known.setdefault(sink, set()).add(time)
        super()._deliver(sink, time)

    def _keep(self, until: int | None = None) -> None:
        while self._waiting and (until is None or self._waiting[-1][1] <= until):
            part, _ = self._waiting.pop()
            self.states[part] = self._entities[part].copy()

    def _process(self) -> None:
        self._keep(self._queue[0][0])
        super()._process()

    def go(self, until: int) -> None:
        self._process_until(until)
        self._keep()


@dataclass
class Chip:
    """The circuit as elements that work in the same ticks."""

    circuit: Circuit
    leaves: list[Leaf] = field(default_factory=list[Leaf])
    # Each input of an element or output of the circuit, with the source of its signals and the generations between them.
    sources: dict[Endpoint, tuple[Endpoint, int] | None] = field(
        default_factory=dict[Endpoint, 'tuple[Endpoint, int] | None']
    )
    # How many generations a tick is, and how many ticks go by before the first slot.
    beat: int = 1
    lead: int = 0

    def __post_init__(self) -> None:
        shape = self.circuit.element.variants[0]
        self.drivers: dict[Endpoint, Connection] = {}
        self.through: dict[Endpoint, Endpoint] = {}
        self.leaves = [*self._find(self.circuit)]
        self.of = {port: leaf for leaf in self.leaves for port in leaf.part.ports.values()}
        pins = [pin for pin in self.circuit.pins.values() if not pin.source]
        sinks = [leaf.part.ports[name] for leaf in self.leaves for name in leaf.part.variant.inputs]
        self.sources = {sink: self._origin(sink) for sink in [*sinks, *pins]}
        self.starts = {leaf.part: leaf.start for leaf in self.leaves}
        self.ends = {self.circuit.pins[name]: delay for name, delay in shape.delay.items()}

        clocked = [leaf for leaf in self.leaves if leaf.part.variant.clocked]
        # A clock that only gives a signal each time is on in each tick, when it is faster than all the others.
        always = {
            leaf.part
            for leaf in clocked
            if (not leaf.part.variant.inputs and not remembers(leaf.entity))
            or (isinstance(leaf.entity.verilog, Hardware) and leaf.entity.verilog.often)
        }
        self.beat = gcd(*(leaf.period for leaf in clocked if leaf.part not in always))
        for leaf in clocked:
            if leaf.part in always and (not self.beat or self.beat % leaf.period):
                self.beat = gcd(self.beat, leaf.period)
        self.beat = self.beat or (shape.period.least if shape.period else 1)
        self.ratio = {leaf.part: max(leaf.period // self.beat, 1) if leaf in clocked else 1 for leaf in self.leaves}

        first = Start(self.circuit, {})
        self.wires = first.wires
        before = [self._start(sink) - min(times) for sink, times in self.wires.items()]
        self.lead = max([0, *(-(-time // self.beat) for time in before)])
        back = self.lead * self.beat
        begins = Start(self.circuit, {part: start - back for part, start in self.starts.items()})
        begins.go(max([0, *self.starts.values()]) + max([0, *(self.late(sink) for sink in self.sources)]) * self.beat)
        self.arrivals = begins.arrivals
        self.states = begins.states

    def _find(self, circuit: Circuit, path: str = '', start: int = 0) -> Iterator[Leaf]:
        """All the elements, with the names and the lights as in the simulation."""
        assert circuit.element  # compiled, so it is known when each one starts
        self.drivers |= {link.sink: link for link in circuit.connections}
        names = circuit.visible
        for part in circuit.parts:
            begins = start + circuit.starts[part]
            if isinstance(part.entity, Circuit):
                for name, pin in part.entity.pins.items():
                    if name in part.ports:
                        self.through |= {pin: part.ports[name]} if pin.source else {part.ports[name]: pin}
                yield from self._find(part.entity, f'{path}{part.name}.', begins)
                continue
            known = circuit.element.variants[0].lights
            lights = {
                name: known['.'.join(filter(None, [names.get(part, part.name), name]))].apart
                for name in part.variant.lights
            }
            yield Leaf(path + names.get(part, part.name), part, part.fresh or part.entity, begins, lights)

    def _origin(self, sink: Endpoint) -> tuple[Endpoint, int] | None:
        """Where the signals come from, through the pins of nested circuits. An input without a wire has no source."""
        delay = 0
        while True:
            if sink not in self.drivers:
                return None
            link = self.drivers[sink]
            delay += link.delay
            source = link.source
            while source in self.through and source not in self.of:
                inner = self.through[source]
                if inner.source:
                    # It is an output of an element around, or a pin there.
                    source = inner
                    continue
                sink = inner
                break
            else:
                return (source, delay) if source in self.of or source in self.circuit.pins.values() else None

    def _start(self, sink: Endpoint) -> int:
        return self.of[sink].start if sink in self.of else self.ends[sink]

    def _ticks(self, sink: Endpoint, times: set[int], what: str) -> set[int]:
        """Generations as ticks of the chip, as the sink sees them."""
        found: set[int] = set()
        for time in times:
            tick, rest = divmod(time - self._start(sink), self.beat)
            if rest:
                raise ValueError(f'{what} {sink.name} {rest} generations after a slot, and a chip has only whole ones')
            found.add(tick + self.lead)
        return found

    def late(self, sink: Endpoint) -> int:
        """How many ticks later the signals of a source are needed."""
        origin = self.sources[sink]
        if origin is None:
            return 0
        source, delay = origin
        leaf = self.of.get(source)
        if leaf:
            name = next(name for name, port in leaf.part.ports.items() if port is source)
            delay += leaf.start + leaf.part.variant.delay[name]
            if leaf.period < self.beat:
                return 0
        ticks = self._ticks(sink, {delay}, 'the signals come to')
        return ticks.pop() - self.lead

    def waiting(self, sink: Endpoint) -> set[int]:
        """The ticks in which a signal comes that was on its way at the start already."""
        late = self.late(sink)
        end = self._start(sink) + (late - self.lead) * self.beat
        early = {
            time
            for time in self.arrivals.get(sink, set[int]())
            if self._start(sink) - self.lead * self.beat <= time < end
        }
        return self._ticks(sink, early | self.wires.get(sink, set()), 'a signal on its way comes to')

    def silent(self, leaf: Leaf) -> int:
        """The first tick in which it works, as its clock may start later than the chip."""
        if not self.lead or not leaf.part.variant.clocked:
            return 0
        delays = leaf.part.variant.delay.values()
        # As in the simulation, one with inputs worked for so long that what comes out in the generation 0 is there.
        begins = (-max(delays, default=0) // leaf.period) * leaf.period if leaf.part.variant.inputs else 0
        return max(0, self.lead - (leaf.start - begins) // self.beat)

    def mute(self, leaf: Leaf, name: str) -> int:
        """The first tick in which an output counts, as the wires behind it are empty at the start."""
        if not self.lead or not leaf.part.variant.clocked:
            return 0
        early = leaf.start + leaf.part.variant.delay[name]
        return max(self.silent(leaf), self.lead - early // self.beat)


def to_verilog_model(circuit: Circuit) -> str:
    """A module of the circuit, with one for each kind of element in it."""
    shape = circuit.element.variants[0]
    if not shape.outputs and not shape.lights:
        raise ValueError(no_signs(circuit.name))
    chip = Chip(circuit)
    module = naming(set())(circuit.name)
    named = naming()
    inputs = {pin: named(name) for name, pin in circuit.pins.items() if pin.source}
    outputs = {pin: named(name) for name, pin in circuit.pins.items() if not pin.source}
    keys = {
        (leaf.part, name): '.'.join(filter(None, [leaf.name, name])) for leaf in chip.leaves for name in leaf.lights
    }
    pins = {key: named(f'light_{key}') for key in in_order(keys.values())}

    kinds: dict[tuple[str, str], str] = {}
    texts: list[str] = []
    naming_modules = naming({module})
    wires: list[str] = []
    lines: list[str] = []

    def kind(name: str, ports: list[str], parameters: list[str], body: str) -> str:
        """The name of a module, which is written once for all the elements that are the same."""
        if (name, body) not in kinds:
            kinds[name, body] = found = naming_modules(f'{module}_{name}')
            header = f' #(parameter {", ".join(f"{each} = 0" for each in parameters)})' if parameters else ''
            listed = ',\n'.join(f'    {port}' for port in ports)
            texts.append(f'module {found}{header} (\n{listed}\n);\n{indent(body, "    ")}\nendmodule')
        return kinds[name, body]

    def place(kind: str, name: str, parameters: dict[str, str | int], ports: dict[str, str]) -> None:
        given = f' #({", ".join(f".{each}({value})" for each, value in parameters.items())})' if parameters else ''
        lines.append(f'{kind}{given} {name} ({", ".join(f".{port}({wire})" for port, wire in ports.items())});')

    def wire(text: str) -> str:
        wires.append(named(text))
        return wires[-1]

    # The counters of ticks: until the circuit works as a whole, and for the elements that do not work in each one.
    most = max(
        [0, *(chip.silent(leaf) for leaf in chip.leaves)]
        + [chip.mute(leaf, name) for leaf in chip.leaves for name in leaf.part.variant.delay]
    )
    counters: list[str] = []
    if most:
        size = most.bit_length()
        counters += [
            '// How many ticks have gone by, as not everything works from the first one on.',
            f'reg [{size - 1}:0] age;',
            f"always @(posedge clk) age <= reset ? {size}'d0 : age + (age != {size}'d{most});",
        ]
    slow: dict[int, str] = {}
    for ratio in sorted({*chip.ratio.values()} - {1}):
        size = (ratio - 1).bit_length()
        turn, slow[ratio] = named(f'turn_{ratio}'), named(f'tick_{ratio}')
        counters += [
            f'// For what works only once in {ratio} ticks.',
            f'reg [{size - 1}:0] {turn};',
            f'wire {slow[ratio]} = {turn} == 0;',
            f"always @(posedge clk) {turn} <= reset ? {size}'d{-chip.lead % ratio} : "
            f"{turn} == {size}'d{ratio - 1} ? {size}'d0 : {turn} + 1'b1;",
        ]

    # A crossing is only a place where wires meet in the plane.
    only_wires = {
        leaf.part
        for leaf in chip.leaves
        if leaf.entity.passes.keys() == set(leaf.entity.output) and leaf.entity.output and not leaf.lights
    }
    signals: dict[Endpoint, str] = dict(inputs)
    for leaf in chip.leaves:
        for name in leaf.part.variant.outputs:
            if leaf.entity.passes.get(name) not in leaf.part.variant.inputs:
                signals[leaf.part.ports[name]] = wire(f'{leaf.name}_{name}')
    values: dict[Endpoint, str] = {}

    def value(sink: Endpoint) -> str:
        """The wire with the signals that come to a sink."""
        if sink in values:
            return values[sink]
        origin = chip.sources[sink]
        if origin is None:
            return "1'b0"
        source, _ = origin
        if source in signals:
            found = signals[source]
        else:
            leaf = chip.of[source]
            output = next(name for name, port in leaf.part.ports.items() if port is source)
            found = value(leaf.part.ports[leaf.entity.passes[output]])
        late, waiting = chip.late(sink), chip.waiting(sink)
        if late or waiting:
            bits = max([late, *(tick + 1 for tick in waiting)])
            owner = f'{chip.of[sink].name}_' if sink in chip.of else ''
            behind = wire(f'{owner}{sink.name.split(".")[-1]}_late')
            ports = ['input  wire clk', 'input  wire reset', 'input  wire A', 'output wire Y']
            place(
                kind('late', ports, ['LATE', 'BITS', 'START'], LATE.strip('\n')),
                named(f'{behind}_wire'),
                {'LATE': late, 'BITS': bits, 'START': binary(tick in waiting for tick in range(bits))},
                {'clk': 'clk', 'reset': 'reset', 'A': found, 'Y': behind},
            )
            found = behind
        values[sink] = found
        return found

    for leaf in chip.leaves:
        if leaf.part in only_wires:
            continue
        part, entity = leaf.part, chip.states[leaf.part]
        found = hardware(entity, leaf.name)
        body = found.body
        state = 'posedge clk' in body
        ratio, silent = chip.ratio[part], chip.silent(leaf)
        works = [slow[ratio]] if ratio > 1 else []
        works += [f'age >= {silent}'] if silent else []
        connected = {'clk': 'clk', 'reset': 'reset', 'tick': ' && '.join(works) or "1'b1"} if state else {}
        ports = [f'input  wire {name}' for name in connected]
        for name in entity.input:
            ports.append(f'input  wire {name}')
            connected[name] = value(part.ports[name]) if name in part.variant.inputs else "1'b0"
        for name in entity.output:
            ports.append(f'output wire {name}')
            port = part.ports.get(name)
            if port not in signals:
                # A crossing in a gate. The module has it, as it is the same element, and nothing is connected here.
                connected[name] = ''
                continue
            mute = chip.mute(leaf, name)
            gates = [slow[ratio]] if ratio > 1 else []
            gates += [f'age >= {mute}'] if mute else []
            connected[name] = signals[port]
            if gates:
                connected[name] = wire(f'{leaf.name}_{name}_raw')
                lines.append(f'assign {signals[port]} = {connected[name]} && {" && ".join(gates)};')
        for name, apart in leaf.lights.items():
            port = f'light_{name}' if name else 'light'
            port = re.sub(r'\W', '_', port)
            ports.append(f'output wire {port}')
            connected[port] = pin = pins[keys[part, name]]
            if ratio > 1:
                # It shows what it has got the last time.
                connected[port] = wire(f'{leaf.name}_{name}_now')
                place(
                    kind(
                        'keep',
                        ['input  wire clk', 'input  wire tick', 'input  wire A', 'output wire Y'],
                        [],
                        KEEP.strip('\n'),
                    ),
                    named(f'{pin}_keep'),
                    {},
                    {'clk': 'clk', 'tick': slow[ratio], 'A': connected[port], 'Y': pin},
                )
            ticks = -(-apart // chip.beat)
            if ticks > 1 and not part.variant.clocked and not part.variant.lights[name].keeps:
                # Slow signals keep it lit until the next one.
                connected[port] = wire(f'{leaf.name}_{name}_now')
                place(
                    kind(
                        'hold',
                        ['input  wire clk', 'input  wire reset', 'input  wire A', 'output wire Y'],
                        ['TICKS'],
                        HOLD.strip('\n'),
                    ),
                    named(f'{pin}_hold'),
                    {'TICKS': ticks},
                    {'clk': 'clk', 'reset': 'reset', 'A': connected[port], 'Y': pin},
                )
        passing = [
            f'assign {output} = {source};' for output, source in entity.passes.items() if 'assign ' + output not in body
        ]
        body = '\n'.join(filter(None, [body, *passing]))
        place(
            kind(entity.element.name, ports, [*found.parameters], body),
            named(f'the_{leaf.name}'),
            dict(found.parameters),
            connected,
        )
    lines += [f'assign {name} = {value(pin)};' for pin, name in outputs.items()]

    period = shape.period.least if shape.period else chip.beat
    about = [
        f'{circuit.name} from the elements of its model. It is made by wirematrix export.',
        '',
        f'Each tick of clk is a period of {chip.beat} generations in WireWorld. After a tick with reset all is as at the start.',
    ]
    if inputs and period > chip.beat:
        about.append(f'The inputs may have a signal once in {period // chip.beat} ticks, beginning with the first one.')
    if chip.lead:
        about.append(
            f'The signals that are on the wires at the start take {chip.lead} ticks. The ones of the inputs come after them.'
        )
    listed = [
        *(f'input  wire {name}' for name in ('clk', 'reset', *inputs.values())),
        *(f'output wire {name}' for name in (*outputs.values(), *pins.values())),
    ]
    top = [
        *(f'// {line}'.rstrip() for line in about),
        '',
        f'module {module} (',
        ',\n'.join(f'    {port}' for port in listed),
        ');',
        *(f'    {line}' for line in [*(f'wire {name};' for name in wires), *counters]),
        '',
        *(f'    {line}' for line in lines),
        'endmodule',
    ]
    return '\n\n'.join(['\n'.join(top), *texts]) + '\n'
