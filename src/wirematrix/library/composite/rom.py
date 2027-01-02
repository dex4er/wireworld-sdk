from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from functools import cache, partial

from wirematrix.circuit import Circuit, Composite, Part
from wirematrix.element import Element
from wirematrix.hardware import Hardware, binary, flip_flops, literal, together
from wirematrix.library.basic import BitSequence, Clock, FlipFlopD, Or, Shift, Xor

from .gates import And

# How many words go around in the loops, whether all of them are used or not.
PLACES = 16
# From one column to the next one, in cells, and so in generations.
APART = 24


def late_for_4(weight: int) -> Circuit:
    """The pulse P goes on to Y, and it comes so many periods later when there is a signal on B."""
    circuit = Circuit(f'Late{weight}', period=4)
    pulse = circuit.add_input('P', at=(0, 2))
    bit = circuit.add_input('B', at=(16, 0), facing='N')
    long = circuit.add(And, at=(3, 6), orientation='m270', variant=2)
    short = circuit.add(Xor, at=(3, 25), orientation='m180', variant=1)
    wait = circuit.add(Shift(weight, 4), at=(15, 13), orientation='m180')
    either = circuit.add(Or, at=(17, 31))

    pulse >> long.A
    bit >> long.B
    pulse >> short.A
    long.Y >> short.B
    long.Y >> wait.A
    wait.Y >> either.A
    short.Y >> either.B
    either.Y >> circuit.add_output('Y', at=(27, 30))
    return circuit


def late_for_6(weight: int) -> Circuit:
    """The same with small gates."""
    circuit = Circuit(f'Late{weight}', period=6)
    pulse = circuit.add_input('P', at=(-1, 14))
    bit = circuit.add_input('B', at=(5, -2), facing='N')
    long = circuit.add(And, at=(0, 0), orientation='m90', variant=0)
    short = circuit.add(Xor, at=(14, 10), orientation='m180', variant=0)
    wait = circuit.add(Shift(weight, 6), at=(20, 0), orientation='m180')
    either = circuit.add(Or, at=(28, 12))

    pulse >> long.A
    bit >> long.B
    pulse >> short.A
    long.Y >> short.B
    long.Y >> wait.A
    wait.Y >> either.A
    short.Y >> either.B
    either.Y >> circuit.add_output('Y', at=(33, 14))
    return circuit


def column_for_4(name: str, bits: int) -> Circuit:
    """Q is on after a pulse on C when there is a 1 in the place of the loop that is just passing."""
    circuit = Circuit(f'Column{name}', period=4)
    pulse = circuit.add_input('C', at=(-3, -2), facing='N')
    kept = circuit.add(FlipFlopD, at=(0, 0), orientation='r180', variant=0)
    column = circuit.add(BitSequence(bits, PLACES, 4), at=(-5, 19), orientation='r180')

    column.Q >> kept.D
    pulse >> kept.C
    kept.Q >> circuit.add_output('Q', at=(-5, 28), facing='S')
    return circuit


def column_for_6(name: str, bits: int) -> Circuit:
    """The same with a loop of longer rows."""
    circuit = Circuit(f'Column{name}', period=6)
    pulse = circuit.add_input('C', at=(-3, -3), facing='N')
    kept = circuit.add(FlipFlopD, at=(0, 0), orientation='m270', variant=1)
    column = circuit.add(BitSequence(bits, PLACES, 6), at=(-6, 7), orientation='m180')

    column.Q >> kept.D
    pulse >> kept.C
    kept.Q >> circuit.add_output('Q', at=(11, 26), facing='S')
    return circuit


@dataclass(frozen=True)
class Plan:
    """What a memory for one period is made of, and where its parts are. The first stage is at (0, 0)."""

    late: Callable[[int], Circuit]
    column: Callable[[str, int], Circuit]
    start: tuple[int, int]
    # From one stage to the next one.
    apart: int
    # The input of a stage, from its left side.
    address: tuple[int, int]
    # The rightmost column, from the last stage, and the output below it.
    first: tuple[int, int]
    output: tuple[int, int]


PLANS = {
    4: Plan(late_for_4, column_for_4, (-23, 3), 33, (16, -26), (3, 39), (3, 71)),
    6: Plan(late_for_6, column_for_6, (-24, 0), 39, (5, -34), (16, 24), (33, 56)),
}


# From the period, the address, the columns, the periods before the pulse starts, and the places by which each column is turned.
type Builder = Callable[
    [int, Sequence[str], Sequence[tuple[str, int]], int, dict[str, int]], tuple[Circuit, dict[str, Part]]
]


def lookup(
    period: int, address: Sequence[str], columns: Sequence[tuple[str, int]], build: Builder | None = None
) -> Circuit:
    """A memory with these inputs, from the lowest bit of the address, and with these outputs from the left to the right.

    Each output has a number with its bit in all the words, the one of the first word is the lowest.
    The columns are in a row, or where another builder puts them.
    """
    build = build or connected
    circuit, parts = build(period, address, columns, 0, {})
    # The delays tell when the pulse comes to each column, and so which place is passing there.
    delay = circuit.element.variants[0].delay
    # The logic is called for the first time so many periods before the generation 0. The pulse has to start just then.
    start = max(delay.values()) // -period % PLACES
    turns = {
        name: (delay[name] - way(circuit, part, name) - part.variant.delay['Q']) // period + start
        for name, part in parts.items()
    }
    return build(period, address, columns, start, turns)[0]


def way(circuit: Circuit, part: Part, name: str) -> int:
    """The time from the output Q of a part to a pin, along the wires between them."""
    drivers = {link.sink: link for link in circuit.connections}
    owners = {port: part for part in circuit.parts for port in part.ports.values()}
    link = drivers[circuit.pins[name]]
    time = link.delay
    while link.source is not part.ports['Q']:
        wire = owners[link.source]
        link = drivers[wire.ports['A']]
        time += wire.variant.delay['Y'] + link.delay
    return time


def connected(
    period: int, address: Sequence[str], columns: Sequence[tuple[str, int]], start: int, turns: dict[str, int]
) -> tuple[Circuit, dict[str, Part]]:
    """The circuit whose pulse starts so many periods late, and with the columns turned by so many places."""
    plan = PLANS[period]
    circuit = Circuit(f'RomFor{period}', period=period)
    pulse = circuit.add(Clock(PLACES * period, first=start * period, pace=period), at=plan.start).Y
    x = 0
    for bit, name in enumerate(address):
        x = bit * plan.apart
        stage = circuit.add(plan.late(2**bit), at=(x, 0))
        circuit.add_input(name, at=(x + plan.address[0], plan.address[1]), facing='N') >> stage.B
        pulse >> stage.P
        pulse = stage.Y

    parts: dict[str, Part] = {}
    for number, (name, bits) in enumerate(reversed(columns)):
        turned = sum(1 << (place + turns.get(name, 0)) % PLACES for place in range(PLACES) if bits >> place & 1)
        left = x - number * APART
        part = parts[name] = circuit.add(plan.column(name, turned), at=(left + plan.first[0], plan.first[1]))
        pulse >> part.C
        part.Q >> circuit.add_output(name, at=(left + plan.output[0], plan.output[1]), facing='S')
    return circuit, parts


def table(number: str, size: int, outputs: str, bits: int, words: Sequence[int]) -> str:
    """Lines of Verilog that give the word of a number. Without one it is all zeros."""
    return '\n'.join(
        [
            f'reg [{bits - 1}:0] word;',
            f'assign {outputs} = word;',
            'always @*',
            f'    case ({number})',
            *(f"        {literal(place, size)}: word = {bits}'b{word:0{bits}b};" for place, word in enumerate(words)),
            f'        default: word = {literal(0, bits)};',
            '    endcase',
        ]
    )


class Search:
    """What the stages do in each period: the state of a memory without its cells."""

    def __init__(self, lines: int) -> None:
        # The word that passes in the loops.
        self.passing = 0
        # The pulses that wait in each stage, for as many periods as the bit is worth.
        self.waiting = [[False] * 2**bit for bit in range(lines)]
        # The one that the flip-flops have.
        self.found = 0

    def step(self, address: Iterable[bool]) -> int:
        """The word that is shown in this period, before the pulse finds another one."""
        shown = self.found
        pulse = self.passing == 0
        for on, stage in zip(address, self.waiting, strict=True):
            stage.append(pulse and on)
            pulse = stage.pop(0) or (pulse and not on)
        if pulse:
            self.found = self.passing
        self.passing = (self.passing + 1) % PLACES
        return shown

    def hardware(self, address: Sequence[str], outputs: Sequence[str], words: Sequence[int]) -> Hardware:
        """The same in Verilog, with the names of the inputs and outputs from the lowest bit. No word is as one of zeros."""
        size = (PLACES - 1).bit_length()
        lines = [f'reg [{size - 1}:0] passing, found;', f'wire pulse0 = passing == {literal(0, size)};']
        states = flip_flops('passing', f'passing + {literal(1, size)}', 'PASSING')
        start: dict[str, str | int] = {'PASSING': literal(self.passing, size), 'START': literal(self.found, size)}
        for bit, (name, stage) in enumerate(zip(address, self.waiting, strict=True)):
            lines += [
                f'reg [{len(stage) - 1}:0] stage{bit};',
                f'wire pulse{bit + 1} = stage{bit}[0] | (pulse{bit} & ~{name});',
            ]
            states += flip_flops(f'stage{bit}', f'{{pulse{bit} & {name}, stage{bit}}} >> 1', f'STAGE{bit}')
            start[f'STAGE{bit}'] = binary(stage)
        states += flip_flops('found', f'pulse{len(address)} ? passing : found')
        return Hardware(
            '\n'.join([*lines, table('found', size, together(outputs), len(outputs), words), states]), start
        )


class Rom:
    """A memory that is only read: it shows the word whose number is on the address inputs.

    Rom([3, 5, 2, 7], bits=4) has the address A0 and A1, from the lowest bit, and the word on Q0, Q1, Q2 and Q3. There can
    be 2 to 16 words of any number of bits, and there are as many inputs as the number of words needs.

        A1  A0    Q3 Q2 Q1 Q0
        0   0     .  .  1  1    3
        0   1     .  1  .  1    5
        1   0     .  .  1  .    2
        1   1     .  1  1  1    7

    It is for all that never changes: the program of a washing machine, the shapes of letters on a screen, a table of
    sines. It can also stand for any gates at all. With the inputs as the address, the words are the table of truth, so a
    single Rom replaces a tangle of gates and of the wires that cross between them.

        start --> 1 --> 2 --> 4 --> 8 --> column, flip-flop --> Q0
                  |     |     |     |  +-> column, flip-flop --> Q1
                  A0    A1    A2    A3 +-> ...

    In WireWorld the words turn. A memory of wire has no addresses: each bit of all the words goes around in a loop, one word in
    each period, and all that one can choose is the moment to look. So the address is made into time. A pulse starts once in
    a round, when the word 0 passes, and goes through a stage for each bit of the address. In each of them there are two
    ways. When the bit is 0, it takes the short one. When it is 1, it takes the long one, which has 1, 2, 4 or 8 periods
    more. For the word 13, which is 8 + 4 + 1, these are 13 periods together, so the pulse comes just when the 13 passes. The
    first computers with mercury tubes or magnetic drums waited for their data in the same way.

    What is found has to stay until the next round, so a D flip-flop takes the bit when the pulse comes. As long as it keeps
    a 1, a signal comes out in each period. The bits of the address have to be there all the time as well, as from
    flip-flops. An address that changes in the first half of a round, while the pulse is still in the stages, may give a
    wrong word until the next pulse, as some stages see the old one and some the new one. In the second half it is always safe.

    There are two shapes, for signals every 4 and every 6 generations. In a stage an And opens the long way, and an Xor
    closes the short one at the same moment, as two signals cancel each other there. No wires cross in it. The pulse goes through
    the stages from the left to the right, and then back along the columns. It needs 24 generations from one column to the
    next, and in this time they turn by 6 words, or by 4. So each of them starts turned by as much more than the one before
    it, and the pulse finds the same word in all of them. The folded wires at the top make the higher bits of the address
    wait until the pulse has come to their stages.
    """

    def __init__(self, words: Iterable[int], bits: int) -> None:
        self.words = tuple(words)
        self.bits = bits
        self.constant = len(self.words) * bits
        if not 2 <= len(self.words) <= PLACES:
            raise ValueError(f'there can be 2 to {PLACES} words, not {len(self.words)}')
        if bits < 1:
            raise ValueError(f'a word has at least 1 bit, not {bits}')
        for word in self.words:
            if not 0 <= word < 1 << bits:
                raise ValueError(f'{word} does not fit into {bits} bits')
        self.lines = (len(self.words) - 1).bit_length()
        self.element = rom(self.words, bits, self.lines)
        self.search = Search(self.lines)

    @property
    def verilog(self) -> Hardware:
        address = [f'A{line}' for line in range(self.lines)]
        return self.search.hardware(address, [f'Q{bit}' for bit in range(self.bits)], self.words)

    def logic(self) -> None:
        shown = self.search.step(bool(getattr(self, f'A{line}')) for line in range(self.lines))
        word = self.words[shown] if shown < len(self.words) else 0
        for bit in range(self.bits):
            setattr(self, f'Q{bit}', bool(word >> bit & 1))


@cache
def rom(words: tuple[int, ...], bits: int, lines: int) -> Element:
    """The shapes for 4 and for 6."""
    address = [f'A{line}' for line in range(lines)]
    # The highest bit is at the left, as in a number that is written down.
    columns = [
        (f'Q{bit}', sum((word >> bit & 1) << place for place, word in enumerate(words)))
        for bit in reversed(range(bits))
    ]
    outputs = [f'Q{bit}' for bit in range(bits)]
    shapes = [Composite(partial(lookup, period, address, columns), turn=PLACES) for period in PLANS]
    return Element('Rom', [shape.variant(address, outputs) for shape in shapes])
