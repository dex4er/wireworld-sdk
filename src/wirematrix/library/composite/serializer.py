from dataclasses import dataclass
from functools import cache, partial

from wirematrix.circuit import Circuit, Composite, TimingError
from wirematrix.element import Element, Input, Output
from wirematrix.hardware import Hardware, binary, flip_flops, literal, together
from wirematrix.library.basic import Or, Shift

from .cross_and import CrossAnd

MOST_BITS = 16
# How high the folded wires of the data are, in cells. They need about so much more for each bit, and at most so much.
HIGHER = 4
HIGHEST = 100


@dataclass(frozen=True)
class Plan:
    """Where the parts for one bit are, from the corner of its gate, and how far it is to the next bit."""

    gate: int
    apart: int
    load: int
    data: int
    late: tuple[int, int]
    turned: str
    join: tuple[int, int]
    output: tuple[int, int]


PLANS = {
    4: Plan(1, 27, 0, 4, (10, 22), 'r0', (24, 20), (28, 21)),
    6: Plan(0, 17, -1, 1, (2, 16), 'm180', (11, 12), (21, 13)),
}


def register(period: int, bits: int) -> Circuit:
    """The register, as low as the folded wires of the data let it be."""
    for height in range(max(8, HIGHER * bits - 6), HIGHEST, 2):
        circuit = connected(period, bits, height)
        try:
            _ = circuit.element
        except TimingError:
            # There is no room yet for the lowest bit, which waits for the longest time.
            continue
        return circuit
    raise TimingError(f'no room for the wires of {bits} bits')


def connected(period: int, bits: int, height: int) -> Circuit:
    """The register with its inputs so many cells above the gates."""
    plan = PLANS[period]
    circuit = Circuit(f'SerializerFor{period}', period=period)
    order = circuit.add_input('C', at=(plan.load, -height), facing='N')
    row = None
    for place, bit in enumerate(reversed(range(bits))):
        x = place * plan.apart
        gate = circuit.add(CrossAnd, at=(x, 0), variant=plan.gate)
        circuit.add_input(f'D{bit}', at=(x + plan.data, -height), facing='N') >> gate.B
        order >> gate.A
        order = gate.Z
        if row is None:
            row = gate.Y
            continue
        late = circuit.add(Shift(1, period), at=(x + plan.late[0], plan.late[1]), orientation=plan.turned)
        join = circuit.add(Or, at=(x + plan.join[0], plan.join[1]))
        row >> late.A
        gate.Y >> join.A
        late.Y >> join.B
        row = join.Y
    assert row
    row >> circuit.add_output('Q', at=((bits - 1) * plan.apart + plan.output[0], plan.output[1]))
    return circuit


class Serializer:
    """Takes a number from many wires at once, and sends its bits one after another on a single one, the lowest first.

    Serializer(4) has the inputs D0, D1, D2 and D3, from the lowest bit. A signal on C takes all of them at the same moment.
    D0 comes out on Q at once, and the others follow it, one in each period:

        C  D3 D2 D1 D0    Q
        1  .  1  1  .     .
        .  .  .  .  .     1
        .  .  .  .  .     1
        .  .  .  .  .     .

    It is a shift register that is loaded in parallel and read in series. Each cable with a letter S in its name, as USB or
    SATA, has one at its end: a few wires are cheaper than many, and they do not have to be equally long. The keys of a
    gamepad come to the console through one too. In a computer that calculates bit by bit it is the way from a memory, which
    gives a whole word, to the adder, which wants to have its bits in a row.

        C --> & ------> & ------> & ------> &
              |D3       |D2       |D1       |D0
              +-> 1 --> or -> 1 -> or -> 1 -> or --> Q

    In electronics each bit has a flip-flop, with a switch before it: either the bit from the outside, or the one of the
    neighbour. In WireWorld a wire holds what is on its way, so no flip-flops are needed. The order goes along the row of
    gates, and what they let through falls on one common wire. Between two bits the way along this wire takes one period more
    than the way of the order, and that alone puts them one behind the other.

    There is no switch either: what is still on the wire is not lost when the next order comes, and both numbers would be
    mixed. So there have to be at least as many periods between two signals on C as there are bits.
    """

    C: Input
    Q: Output

    def __init__(self, bits: int) -> None:
        if not 2 <= bits <= MOST_BITS:
            raise ValueError(f'there can be 2 to {MOST_BITS} bits, not {bits}')
        self.bits = bits
        self.element = serializer(bits)
        # What comes out in this period and in the next ones.
        self.row = [False] * bits
        # The lowest one leaves at once.
        self.capacity = bits - 1

    @property
    def verilog(self) -> Hardware:
        number = together(f'D{bit}' for bit in range(self.bits))
        lines = f"""
            reg [{self.bits - 1}:0] waiting;
            wire [{self.bits - 1}:0] now = waiting | (C ? {number} : {literal(0, self.bits)});
            assign Q = now[0];
        """
        return Hardware([lines, flip_flops('waiting', 'now >> 1')], {'START': binary(self.row)})

    def logic(self) -> None:
        if self.C:
            self.row = [on or bool(getattr(self, f'D{bit}')) for bit, on in enumerate(self.row)]
        self.Q = self.row.pop(0)
        self.row.append(False)


@cache
def serializer(bits: int) -> Element:
    """The shapes for 4 and for 6.

    The order needs time to go from bit to bit, and it comes to the lowest one last. Its wire is therefore folded the most, so
    that all the bits are taken as they were at the same moment.
    """
    inputs = [*(f'D{bit}' for bit in range(bits)), 'C']
    shapes = [Composite(partial(register, period, bits)) for period in PLANS]
    return Element('Serializer', [shape.variant(inputs, ['Q']) for shape in shapes])
