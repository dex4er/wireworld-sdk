from dataclasses import dataclass
from functools import cache, partial

from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Element, Input
from wirematrix.hardware import Hardware, binary, flip_flops, together
from wirematrix.library.basic import FlipFlopD

from .cross import Cross

MOST_BITS = 16

type Place = tuple[int, int, str]


@dataclass(frozen=True)
class Plan:
    """Where the parts for one bit are, from the corner of its crossing, and how far it is to the next one.

    The lowest bit has no crossing, and so the places of its flip-flop, its input and its output are other ones.
    """

    variants: tuple[int, int]
    # How far it is to the next bit, to the right and down.
    right: int
    down: int
    left: int
    width: int
    write: int
    cross: str
    flip_flop: Place
    data: int
    output: int
    last_flip_flop: Place
    last_data: int
    last_output: int


PLANS = {
    4: Plan((2, 0), 20, 15, 0, 21, 3, 'r270', (26, -4, 'r0'), 10, 7, (2, -5, 'm180'), 1, 1),
    6: Plan((0, 1), 18, 9, -1, 18, 5, 'm180', (20, -9, 'r0'), 10, -2, (4, -5, 'm180'), 7, 8),
}


def register(period: int, bits: int) -> Circuit:
    """Stairs from the highest bit, at the top, to the lowest one. The signal of W goes down, and crosses the wire of each bit but the last one."""
    plan = PLANS[period]
    cross, flip_flop = plan.variants
    circuit = Circuit(f'RegisterFor{period}', period=period)
    write = circuit.add_input('W', at=(plan.left, plan.write))
    end = (bits - 1) * plan.right + plan.width
    for step, bit in enumerate(reversed(range(bits))):
        left, top = step * plan.right, step * plan.down
        data = circuit.add_input(f'D{bit}', at=(plan.left, top + (plan.data if bit else plan.last_data)))
        x, y, turned = plan.flip_flop if bit else plan.last_flip_flop
        kept = circuit.add(FlipFlopD, at=(left + x, top + y), orientation=turned, variant=flip_flop)
        if bit:
            over = circuit.add(Cross, at=(left, top), orientation=plan.cross, variant=cross)
            write >> over.B
            data >> over.A
            over.Y >> kept.D
            over.Z >> kept.C
            write = over.Z
        else:
            write >> kept.C
            data >> kept.D
        kept.Q >> circuit.add_output(f'Q{bit}', at=(end, top + (plan.output if bit else plan.last_output)))
    return circuit


class Register:
    """Keeps a number, and takes another one only when it is told to.

    Register(4) has the inputs D0, D1, D2 and D3 and the outputs Q0, Q1, Q2 and Q3, from the lowest bit. The number is there on the
    outputs all the time. Most of the time nobody cares what is on the inputs. Only when a signal comes on W, for "write",
    the register takes the number that is there at this moment:

        W  D    Q
        .  7    0
        1  5    0     the old number is still there
        .  7    5
        .  .    5
        1  2    5
        .  .    2

    A processor is made of registers and of ways between them. They hold what it works on right now: the numbers for the adder, its result,
    the place in the program. An order such as MOV B, A is nothing but a signal on W of the register B while the number of A is on its inputs.

    In the period of the signal on W the outputs still show the old number. So two registers can take their numbers from each
    other at the same time, and none of them gets a new one by mistake.

    Inside is a row of flip-flops, one for each bit, with a common wire for W. Such a row cannot be drawn flat: W has to come to all of
    them, and the wires of the data and of the outputs lead away to both sides. So W goes across the wire of each bit but the last one.

    In WireWorld a crossing takes time, and the signal on W comes to each next bit later. The bits are on stairs for that: each next one is as much
    farther to the right as W is late, and its wire is longer by the same. So the bits meet W without a single loop of wire. On
    the other side it is the other way round, the wires get shorter, and all the outputs change in the same generation.
    """

    W: Input

    # The outputs still have the old number when the new one comes.
    registered = True

    def __init__(self, bits: int) -> None:
        if not 2 <= bits <= MOST_BITS:
            raise ValueError(f'there can be 2 to {MOST_BITS} bits, not {bits}')
        self.bits = bits
        self.element = registers(bits)
        # From the lowest bit.
        self.kept = [False] * bits
        self.capacity = bits

    @property
    def verilog(self) -> Hardware:
        bits = range(self.bits)
        lines = f"""
            reg [{self.bits - 1}:0] kept;
            assign {together(f'Q{bit}' for bit in bits)} = kept;
        """
        number = together(f'D{bit}' for bit in bits)
        return Hardware([lines, flip_flops('kept', f'W ? {number} : kept')], {'START': binary(self.kept)})

    def logic(self) -> None:
        for bit, on in enumerate(self.kept):
            setattr(self, f'Q{bit}', on)
        if self.W:
            self.kept = [bool(getattr(self, f'D{bit}')) for bit in range(self.bits)]


@cache
def registers(bits: int) -> Element:
    """The shapes for 4 and for 6, each one with the small Cross for its rhythm.

    The one for 6 is smaller and faster, as its flip-flops have no clock inside.
    """
    inputs = ['W', *(f'D{bit}' for bit in range(bits))]
    outputs = [f'Q{bit}' for bit in range(bits)]
    shapes = [Composite(partial(register, period, bits)) for period in PLANS]
    return Element('Register', [shape.variant(inputs, outputs) for shape in shapes])
