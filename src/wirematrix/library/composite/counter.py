from dataclasses import dataclass
from functools import cache, partial

from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Element, Input, Output
from wirematrix.hardware import Hardware, binary, flip_flops, literal, together
from wirematrix.library.basic import Delay, FlipFlopD, FlipFlopT, Nimply, Shift, Xor

from .cross_and import CrossAnd

MOST_BITS = 16

type Place = tuple[int, int, str]


@dataclass(frozen=True)
class Plan:
    """Where the parts are for the lowest bit. Each next bit has the same ones, so many cells farther to the right."""

    # Of the flip-flops, the Xor, the CrossAnd and the Nimply.
    variants: tuple[int, int, int, int]
    right: int
    # The inputs, from the top: R and C.
    left: int
    clear: int
    count: int
    stop: Place
    turned: Place
    mark: Place
    changed: Place
    # Whether the Xor gets the two flip-flops the other way round.
    swapped: bool
    carry: Place
    # The outputs at the bottom, and the last carry at the right.
    output: int
    bottom: int
    end: tuple[int, int]
    # What makes the signal of R as late as the carry is at the next bit.
    wait: int
    waiting: Place


PLANS = {
    4: Plan(
        (0, 3, 1, 2), 36, -15, 19, 57, (-6, 49, 'r90'), (16, 44, 'm180'), (32, 30, 'm180'), (42, 41, 'r0'), True,
        (32, 54, 'm270'), 37, 81, (50, 78), 93, (43, 14, 'r0'),
    ),
    6: Plan(
        (1, 0, 0, 0), 27, 4, 20, 44, (5, 32, 'm180'), (11, 30, 'r0'), (23, 18, 'm180'), (32, 28, 'r90'), False,
        (25, 35, 'm270'), 35, 50, (38, 45), 45, (37, 6, 'r0'),
    ),
}  # fmt: skip


def counter(period: int, bits: int) -> Circuit:
    """Equal cells in a row. The signal to clear goes along at the top, the carry below it, and the numbers leave at the bottom."""
    plan = PLANS[period]
    flip_flop, xor, cross, nimply = plan.variants
    circuit = Circuit(f'CounterFor{period}', period=period)
    clear = circuit.add_input('R', at=(plan.left, plan.clear))
    count = circuit.add_input('C', at=(plan.left, plan.count))
    x, y, turned = plan.stop
    stop = circuit.add(Nimply, at=(x, y), orientation=turned, variant=nimply)
    count >> stop.A
    clear >> stop.B
    carry = stop.Y
    for bit in range(bits):
        right = bit * plan.right
        x, y, turned = plan.turned
        state = circuit.add(FlipFlopT, at=(right + x, y), orientation=turned, variant=flip_flop)
        x, y, turned = plan.mark
        mark = circuit.add(FlipFlopD, at=(right + x, y), orientation=turned, variant=flip_flop)
        x, y, turned = plan.changed
        changed = circuit.add(Xor, at=(right + x, y), orientation=turned, variant=xor)
        x, y, turned = plan.carry
        over = circuit.add(CrossAnd, at=(right + x, y), orientation=turned, variant=cross)
        here, there = (changed.A, changed.B) if plan.swapped else (changed.B, changed.A)

        carry >> state.T
        carry >> over.B
        state.Q >> here
        state.Q >> mark.D
        clear >> mark.C
        mark.Q >> there
        changed.Y >> over.A
        over.Z >> circuit.add_output(f'Q{bit}', at=(right + plan.output, plan.bottom), facing='S')
        carry = over.Y
        if bit < bits - 1:
            x, y, turned = plan.waiting
            waiting = circuit.add(Delay(plan.wait), at=(right + x, y), orientation=turned)
            clear >> waiting.A
            clear = waiting.Y
    # The carry belongs to the next period, when the number is 0 again.
    x, y = plan.end
    later = circuit.add(Shift(1, period), at=((bits - 1) * plan.right + x, y))
    carry >> later.A
    later.Y >> circuit.add_output('Carry', at=later.Y.at, facing='E')
    return circuit


class Counter:
    """Counts the signals on C, and begins anew after a signal on R, for "reset".

    Counter(4) has the outputs Q0, Q1, Q2 and Q3, from the lowest bit, and goes from 0 to 15. The number is there all the time, and changes in the
    period after the signal:

        C  R    Q    Carry
        1  .    0
        .  .    1
        1  .    1
        .  .    2
        .  1    2
        .  .    0
        1  1    0              R wins, and the signal on C does not count
        .  .    0

        1  .    15
        .  .    0    1         after the highest number comes 0

    Carry gives a signal together with the 0 after the highest number. It is the C of a second counter, for the higher bits. So it is also a
    divider: one signal comes out for 16 that come in.

    A processor counts with it where it is in the program, a clock counts the seconds, and a display the rows of the picture. With R it can
    stop at any number: a gate that finds the 9 gives the next signal on C to R as well, and after 9 comes 0.

    Each bit changes when all the bits below it are 1. So there is a T flip-flop for each bit, and its signal is the carry from the bit below, which
    goes on to the next bit only when this one is 1.

    A T flip-flop has no way to clear it. In textbooks its state comes back to a gate, which turns over the ones that are 1. Here that would take
    longer than a period. So nothing is cleared. A D flip-flop beside each of them takes the state at the moment of R, and what one sees is the
    difference between both, which is 0 from then on. It is as if one wrote down what the counter of a car shows, and looked only at the distance
    since then. No wire goes back, and the signals can come in each period.

    In WireWorld the carry needs time for each bit, and the higher bits change later than the lower ones. The signal of R has to meet them in the
    same period, and it would be too fast on its straight wire. So there is a delay on its way from each bit to the next one.

    No wires cross, as the carry goes through a CrossAnd. This one lets the number of the bit pass to the other side, where the outputs are.
    """

    C: Input
    R: Input
    Carry: Output

    # The new number and the carry are there from the next period on.
    registered = True

    def __init__(self, bits: int) -> None:
        if not 2 <= bits <= MOST_BITS:
            raise ValueError(f'there can be 2 to {MOST_BITS} bits, not {bits}')
        self.bits = bits
        self.symbol = f'CTR{bits}'
        self.element = counters(bits)
        self.number = 0
        self.over = False
        # The number, and the carry that waits for the next period.
        self.capacity = bits + 1

    @property
    def verilog(self) -> Hardware:
        bits = self.bits
        lines = f"""
            reg [{bits - 1}:0] number;
            reg over;
            wire [{bits}:0] following = R ? {literal(0, bits + 1)} : {{1'b0, number}} + {{{literal(0, bits)}, C}};
            assign {together(f'Q{bit}' for bit in range(bits))} = number;
            assign Carry = over;
        """
        number = flip_flops('number', f'following[{bits - 1}:0]')
        over = flip_flops('over', f'following[{bits}]', 'OVER')
        return Hardware([lines, number, over], {'START': literal(self.number, bits), 'OVER': binary([self.over])})

    def logic(self) -> None:
        for bit in range(self.bits):
            setattr(self, f'Q{bit}', bool(self.number >> bit & 1))
        self.Carry = self.over
        number = 0 if self.R else self.number + self.C
        self.over = number == 1 << self.bits
        self.number = 0 if self.over else number


@cache
def counters(bits: int) -> Element:
    """The shapes for 4 and for 6. The one for 6 is smaller and faster, as its gates have no clock inside."""
    outputs = [*(f'Q{bit}' for bit in range(bits)), 'Carry']
    shapes = [Composite(partial(counter, period, bits)) for period in PLANS]
    return Element('Counter', [shape.variant(['C', 'R'], outputs) for shape in shapes])
