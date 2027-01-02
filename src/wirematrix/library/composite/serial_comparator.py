from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output
from wirematrix.hardware import Hardware, binary, flip_flops
from wirematrix.library.basic import FlipFlopD, FlipFlopRS, Nimply, Shift, Xor


def for_4() -> Circuit:
    circuit = Circuit('SerialComparatorFor4', period=4)
    a = circuit.add_input('A', at=(0, 8))
    b = circuit.add_input('B', at=(0, 19))
    start = circuit.add_input('Start', at=(0, 25))
    different = circuit.add(Xor, at=(1, 11), orientation='r90', variant=1)
    larger = circuit.add(FlipFlopD, at=(14, 0))
    same = circuit.add(FlipFlopRS, at=(15, 17), orientation='r270')
    later = circuit.add(Shift(1, 4), at=(22, 15), orientation='r90')
    greater = circuit.add(Nimply, at=(24, 14), orientation='m180', variant=1)

    a >> different.A
    b >> different.B
    a >> larger.D
    different.Y >> larger.C
    different.Y >> same.R
    start >> same.S
    same.Q >> later.A
    larger.Q >> greater.A
    later.Y >> greater.B
    greater.Y >> circuit.add_output('Greater', at=(33, 20))
    later.Y >> circuit.add_output('Equal', at=(33, 22))
    return circuit


def for_6() -> Circuit:
    circuit = Circuit('SerialComparatorFor6', period=6)
    a = circuit.add_input('A', at=(-1, 0))
    b = circuit.add_input('B', at=(-1, 2))
    start = circuit.add_input('Start', at=(-1, 12))
    different = circuit.add(Xor, at=(2, -2))
    larger = circuit.add(FlipFlopD, at=(11, -11))
    same = circuit.add(FlipFlopRS, at=(6, 6), orientation='r90')
    later = circuit.add(Shift(1, 6), at=(16, 11), orientation='m180')
    greater = circuit.add(Nimply, at=(21, 4), orientation='r90')

    a >> different.A
    b >> different.B
    a >> larger.D
    different.Y >> larger.C
    different.Y >> same.R
    start >> same.S
    same.Q >> later.A
    larger.Q >> greater.A
    later.Y >> greater.B
    greater.Y >> circuit.add_output('Greater', at=(25, 9))
    later.Y >> circuit.add_output('Equal', at=(25, 14))
    return circuit


class SerialComparator:
    """Tells which of two numbers is larger. A and B get a pair of bits in a period, the lowest one first, with a signal on Start.

    We compare numbers from the highest digit, and stop at the first one that differs. Here the lowest bits come
    first, as an adder needs them, so it is the other way round: each pair that differs may be the last one, and its answer
    takes the place of all the earlier ones. What stays at the end is the answer of the highest pair that differs:

        A  B    answer
        0  0    the same as before
        1  1    the same as before
        1  0    A is greater
        0  1    A is less

    So when the bits differ, the answer is simply A, and this is what a D flip-flop does, with A on D and "A and B are different"
    on C. It is the carry of a SerialAdder with one gate less: that one takes the bit when both are equal. A second flip-flop
    knows whether all the pairs have been equal until now. Start turns it on, and a difference turns it off. As long as it is on, what the
    first one has is from the numbers before, so a gate at the end hides it.

        Greater  Equal
           1       0      A > B
           0       1      A = B
           0       0      A < B

    The answer is there from the period after the highest pair on, and it stays until the next numbers, as pauses are pairs of zeros and
    change nothing. Until then the outputs show the answer for the bits that have come already. The next Start may
    come in the first period after a number, and just then the answer about it is on the outputs. So the same signal can put it into
    flip-flops.

    A processor needs it for each "if", a thermostat to turn the heating on, and a search for the best of many numbers
    is made of nothing else.

    Of two flip-flops in it, a D gives its bit a period later than an RS. A wire as long as one period makes both speak
    of the same bits.
    """

    A: Input
    B: Input
    Start: Input
    Greater: Output
    Equal: Output

    capacity = 2

    shapes = [
        # The Xor is at the left, and what it finds goes up to the D flip-flop and down to the RS one. The gate
        # at the right gets the answers of both.
        Composite(for_4),
        # The same with a small Xor. No wires cross in both of them.
        Composite(for_6),
    ]

    def __init__(self) -> None:
        self.larger = False
        self.same = False

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg larger, same;
            wire differ = A ^ B;
            assign Greater = larger & ~same;
            assign Equal = same;
        """
        larger = flip_flops('larger', 'differ ? A : larger', 'LARGER')
        same = flip_flops('same', '~differ & (same | Start)', 'SAME')
        return Hardware([lines, larger, same], {'LARGER': binary([self.larger]), 'SAME': binary([self.same])})

    def logic(self) -> None:
        self.Greater = self.larger and not self.same
        self.Equal = self.same
        if self.Start:
            self.same = True
        if self.A != self.B:
            self.larger = self.A
            self.same = False
