from dataclasses import dataclass
from functools import cache, partial

from wirematrix.circuit import Circuit, Composite, Endpoint, Part
from wirematrix.element import Element, Input, Output
from wirematrix.entity import Model
from wirematrix.hardware import Hardware, together
from wirematrix.library.basic import Nimply, Or, Xor
from wirematrix.wire import Wire, loop, loop_span

MOST_BITS = 16

type Place = tuple[int, int, str]


@dataclass(frozen=True)
class Plan:
    """Where the gates of the lowest bit are, and how far it is to the ones of the next bit."""

    # Of the Xor and of the Nimply.
    variants: tuple[int, int]
    right: int
    down: int
    # How much longer than `right` the carry is on its way to the next bit, and how high the loops are that make the data wait for it.
    late: int
    high: int
    # The inputs and the outputs, with the last carry.
    left: int
    carry: int
    a: int
    b: int
    width: int
    output: int
    end: int
    differ: Place
    total: Place
    both: Place
    passed: Place
    either: Place


PLANS = {
    6: Plan(
        (0, 0), 12, 12, 4, 2, 10, -9, -4, 2, 36, -10, -1,
        (11, -4, 'r0'), (23, -10, 'r0'), (22, 2, 'm180'), (29, -6, 'm180'), (32, -2, 'r0'),
    ),
    4: Plan(
        (1, 1), 24, 10, 2, 2, 25, -14, -6, -1, 62, -15, -6,
        (29, -11, 'r0'), (39, -16, 'r0'), (42, -5, 'r0'), (48, -13, 'r0'), (58, -7, 'r0'),
    ),
}  # fmt: skip


def adder(period: int, bits: int) -> Circuit:
    """Stairs from the lowest bit, at the top, to the highest one, and the carry goes down from step to step."""
    plan = PLANS[period]
    xor, nimply = plan.variants
    circuit = Circuit(f'AdderFor{period}', period=period)
    end = (bits - 1) * plan.right + plan.width
    carry = circuit.add_input('CarryIn', at=(plan.left, plan.carry))
    for bit in range(bits):
        right, down = bit * plan.right, bit * plan.down

        def add(gate: type[Model], place: Place, variant: int, right: int = right, down: int = down) -> Part:
            x, y, turned = place
            return circuit.add(gate, at=(right + x, down + y), orientation=turned, variant=variant)

        a = data(circuit, f'A{bit}', (plan.left, down + plan.a), bit * plan.late, plan.high)
        b = data(circuit, f'B{bit}', (plan.left, down + plan.b), bit * plan.late, plan.high)
        differ, total = add(Xor, plan.differ, xor), add(Xor, plan.total, xor)
        both, passed = add(Nimply, plan.both, nimply), add(Nimply, plan.passed, nimply)
        either = add(Or, plan.either, 0)

        a >> differ.A
        b >> differ.B
        differ.Y >> total.B
        carry >> total.A
        b >> both.A
        differ.Y >> both.B
        differ.Y >> passed.A
        total.Y >> passed.B
        both.Y >> either.B
        passed.Y >> either.A
        total.Y >> circuit.add_output(f'S{bit}', at=(end, down + plan.output))
        carry = either.Y
    carry >> circuit.add_output('Carry', at=(end, (bits - 1) * plan.down + plan.end))
    return circuit


def data(circuit: Circuit, name: str, at: tuple[int, int], late: int, high: int) -> Endpoint:
    """An input whose wire has so many steps more, in loops that go up from it. The router would look for room near the gates, where there is none."""
    pin = circuit.add_input(name, at=at)
    if not late:
        return pin
    path = [(0, 0)]
    while late > 0:
        # The first loop takes the odd step, if there is one.
        steps = min(late, 2 * high + late % 2)
        end = path[-1][0] + loop_span(steps)
        path += [*loop(steps, path[-1]), (end, 0)]
        late -= steps
    path.append((path[-1][0] + 1, 0))
    wire = circuit.add(Wire(path), at=(at[0] + 2, at[1] + min(y for _, y in path)))
    pin >> wire.A
    return wire.Y


class Adder:
    """Adds two numbers, all the bits at once.

    Adder(4) has the inputs A0 to A3 and B0 to B3 and the outputs S0 to S3, from the lowest bit. Carry is the next bit of the sum, and
    CarryIn adds one more:

        A   B   CarryIn    S   Carry
        6   7   .          13  .
        9   9   .          2   1        18 = 16 + 2
        15  .   1          .   1

    With Carry on the CarryIn of another one both add numbers with twice as many bits.

    Each bit adds three signals, as we do on paper: both digits and what is carried from the lower ones. The carry goes from bit to bit like a wave, or
    a ripple, and so this is called a ripple-carry adder. The highest bit of the sum has to wait for all the others.

    In textbooks each bit has two Xor for the sum, and an And beside each of them for the carry. Both get the same two signals, so their wires have to
    cross, and a crossing is expensive in WireWorld. This one looks at what the Xor has found already, and nothing crosses:

        differ = A xor B
        sum    = differ xor carry
        both   = B, but not when they differ        so both are 1, and there is a carry in any case
        passed = differ, but not when the sum is 1  so a carry has come, and it goes on
        carry  = both or passed

    "But not" is a Nimply, which has no clock in WireWorld, as the Xor has none. So it takes the next numbers after 6 generations, or 4, while the
    ones before are still on their way: the numbers go through as on a conveyor belt, however many bits they have.

    The bits stand on stairs. Each next one is farther to the right, and its wires from the left are longer, so the data come later there, as the carry
    does. But the carry also goes through gates, which takes a little longer than a wire of the same length. So the wires of the data have small loops at
    their beginning, more of them with each step. Then the data and the carry meet in each bit in the same way, and there can be any number of bits.

    SerialAdder does the same bit after bit. It is much smaller, but it takes a period for each bit.
    """

    CarryIn: Input
    Carry: Output

    symbol = 'Σ'

    def __init__(self, bits: int) -> None:
        if not 2 <= bits <= MOST_BITS:
            raise ValueError(f'there can be 2 to {MOST_BITS} bits, not {bits}')
        self.bits = bits
        self.element = adders(bits)

    @property
    def verilog(self) -> Hardware:
        a, b, total = (together(f'{name}{bit}' for bit in range(self.bits)) for name in 'ABS')
        return Hardware([f'assign {{Carry, {total}}} = {a} + {b} + CarryIn;'])

    def logic(self) -> None:
        carry = self.CarryIn
        for bit in range(self.bits):
            both = getattr(self, f'A{bit}') + getattr(self, f'B{bit}') + carry
            setattr(self, f'S{bit}', bool(both & 1))
            carry = both > 1
        self.Carry = carry


@cache
def adders(bits: int) -> Element:
    """The same gates on the same stairs, with the small Xor and Nimply for signals 5 or more generations apart, and with the large ones for 4.

    None of them has a clock inside, so the first one is smaller and sooner ready, and is taken unless something around is faster.
    """
    inputs = ['CarryIn', *(f'{name}{bit}' for name in 'AB' for bit in range(bits))]
    outputs = [*(f'S{bit}' for bit in range(bits)), 'Carry']
    shapes = [Composite(partial(adder, period, bits)) for period in PLANS]
    return Element('Adder', [shape.variant(inputs, outputs) for shape in shapes])
