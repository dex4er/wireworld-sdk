from dataclasses import dataclass
from functools import cache, partial

from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Element, Input
from wirematrix.hardware import Hardware, binary, flip_flops, together
from wirematrix.library.basic import FlipFlopD, Shift

from .cross import Cross

MOST_BITS = 16

type Place = tuple[int, int, str]


@dataclass(frozen=True)
class Plan:
    """Where the parts for one bit are, and how far it is to the next one. The lowest bit has no crossing, and so its flip-flop is turned."""

    cross: int
    flip_flop: int
    apart: int
    left: int
    data: int
    order: int
    bottom: int
    late: Place
    over: Place
    bit: Place
    output: int
    last_bit: Place
    last_output: int


PLANS = {
    4: Plan(2, 0, 18, -7, 10, 13, 35, (-6, -2, 'r270'), (-5, 3, 'm270'), (-5, 19, 'm0'), -1, (-8, 21, 'r90'), -1),
    6: Plan(0, 1, 18, 3, 4, 26, 30, (7, -4, 'm180'), (4, 4, 'r0'), (15, 21, 'm270'), 12, (-1, 6, 'r90'), 8),
}


def register(period: int, bits: int) -> Circuit:
    """The highest bit, which came last, is at the left, and each next one is a period farther along the wire of the data."""
    plan = PLANS[period]
    circuit = Circuit(f'DeserializerFor{period}', period=period)
    data = circuit.add_input('D', at=(plan.left, plan.data))
    order = circuit.add_input('C', at=(plan.left, plan.order))
    for bit in reversed(range(bits)):
        start = (bits - 1 - bit) * plan.apart

        late = circuit.add(Shift(1, period), at=(start + plan.late[0], plan.late[1]), orientation=plan.late[2])
        x, y, turned = plan.bit if bit else plan.last_bit
        kept = circuit.add(FlipFlopD, at=(start + x, y), orientation=turned, variant=plan.flip_flop)
        data >> late.A
        data = late.Y
        if bit:
            x, y, turned = plan.over
            over = circuit.add(Cross, at=(start + x, y), orientation=turned, variant=plan.cross)
            data >> over.A
            order >> over.B
            over.Y >> kept.D
            over.Z >> kept.C
            order = over.Z
        else:
            order >> kept.C
            data >> kept.D
        output = plan.output if bit else plan.last_output
        kept.Q >> circuit.add_output(f'Q{bit}', at=(start + output, plan.bottom), facing='S')
    return circuit


class Deserializer:
    """Collects the bits that come one after another on D, and gives the whole number at once, on a wire for each bit.

    A signal on C takes the bits that came just before it. Deserializer(4) has the outputs Q0, Q1, Q2 and Q3, from the lowest
    bit, which comes first. They keep the number until the next signal on C. Here it is 3, and after it 4 comes:

        C  D    Q3 Q2 Q1 Q0
        .  1    .  .  .  .
        .  1    .  .  .  .
        .  .    .  .  .  .
        .  .    .  .  .  .
        1  .    .  .  .  .     the first bit of 4
        .  .    .  .  1  1
        .  1    .  .  1  1
        .  .    .  .  1  1
        1  .    .  .  1  1
        .  .    .  1  .  .

    It is the other end of the cable that begins with a Serializer, and the way from an adder that works bit by bit to whatever
    wants the whole number: a display, or the address of a memory. Many small displays and rows of lamps
    have such a chip, as a microcontroller can then drive all of them with three wires.

        D --> 1 --+--> 1 --+--> 1 --+--> 1 --+
                  |        |        |        |
        C --------|--+-----|--+-----|--+-----|--+
                  D  C     D  C     D  C     D  C
                   Q3       Q2       Q1       Q0

    In electronics it has two rows of flip-flops. The bits move along the first one, by one place in each period, and the second
    one takes them all when the number is complete. With a single row everybody would see the bits move. In WireWorld the first
    row is only a wire, as the bits move along it by themselves, and the places where the wire parts are one period
    from each other. So there is one flip-flop for each bit, and it changes only once for each number.

    The signal of C goes along the same row. It needs some time from one bit to the next one, and the bits need the same and one period
    more. So each flip-flop takes its own bit, and the outputs do not change all together: the highest one is the first.

    As C comes with the first bit of the next number, one signal is enough to end a number and to begin the next one, and no pause is
    needed between them. Bits that nobody asks for just leave at the end of the wire.
    """

    D: Input
    C: Input

    # What the flip-flops show does not depend on the signals of the same period.
    registered = True

    def __init__(self, bits: int) -> None:
        if not 2 <= bits <= MOST_BITS:
            raise ValueError(f'there can be 2 to {MOST_BITS} bits, not {bits}')
        self.bits = bits
        self.element = deserializer(bits)
        # The last bits that came, and the number that is shown, both from the lowest bit.
        self.passed = [False] * bits
        self.kept = [False] * bits
        self.capacity = 2 * bits

    @property
    def verilog(self) -> Hardware:
        lines = f"""
            reg [{self.bits - 1}:0] passed, kept;
            assign {together(f'Q{bit}' for bit in range(self.bits))} = kept;
        """
        passed = flip_flops('passed', '{D, passed} >> 1', 'PASSED')
        kept = flip_flops('kept', 'C ? passed : kept')
        return Hardware([lines, passed, kept], {'PASSED': binary(self.passed), 'START': binary(self.kept)})

    def logic(self) -> None:
        for bit, on in enumerate(self.kept):
            setattr(self, f'Q{bit}', on)
        if self.C:
            self.kept = self.passed
        self.passed = [*self.passed[1:], self.D]


@cache
def deserializer(bits: int) -> Element:
    """The shapes for 4 and for 6.

    The signal of C has to get across the wire of each bit but the last one. Both shapes have a small Cross there, each one the one for its
    rhythm.
    """
    outputs = [f'Q{bit}' for bit in range(bits)]
    shapes = [Composite(partial(register, period, bits)) for period in PLANS]
    return Element('Deserializer', [shape.variant(['D', 'C'], outputs) for shape in shapes])
