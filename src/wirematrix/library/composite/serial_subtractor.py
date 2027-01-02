from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output
from wirematrix.hardware import Hardware, binary, flip_flops
from wirematrix.library.basic import FlipFlopD, Xor


def for_4() -> Circuit:
    circuit = Circuit('SerialSubtractorFor4', period=4)
    a = circuit.add_input('A', at=(0, 0))
    b = circuit.add_input('B', at=(0, 18))
    different = circuit.add(Xor, at=(0, 4), orientation='m270', variant=3)
    borrow = circuit.add(FlipFlopD, at=(12, 5), orientation='m180')
    total = circuit.add(Xor, at=(19, 0), orientation='m270', variant=3)

    a >> different.A
    b >> different.B
    b >> borrow.D
    different.Y >> borrow.C
    different.Y >> total.A
    borrow.Q >> total.B
    total.Y >> circuit.add_output('D', at=(28, 3))
    return circuit


def for_6() -> Circuit:
    circuit = Circuit('SerialSubtractorFor6', period=6)
    a = circuit.add_input('A', at=(0, 0))
    b = circuit.add_input('B', at=(0, 2))
    different = circuit.add(Xor, at=(1, 6))
    borrow = circuit.add(FlipFlopD, at=(9, 6), orientation='m180')
    total = circuit.add(Xor, at=(13, 1), orientation='r270')

    a >> different.A
    b >> different.B
    b >> borrow.D
    different.Y >> borrow.C
    different.Y >> total.A
    borrow.Q >> total.B
    total.Y >> circuit.add_output('D', at=(18, 0))
    return circuit


class SerialSubtractor:
    """Subtracts B from A bit by bit. They get a pair of bits in each period, the lowest one first, and D gives the difference.

    It works as we do on paper. Where the digit of B is larger, one is borrowed from the next place, and has to be paid back there. So all that it has to
    remember is this debt, and each pair of bits says by itself what to do with it:

        A  B    borrow from the next bits
        0  0    the same as before
        1  1    the same as before
        0  1    there is one
        1  0    none

    When both bits are equal, nothing changes, and otherwise the borrow is the same as B. This is what a D flip-flop does, with B on D and "A and B differ" on C.
    An Xor finds the difference, and a second one takes the old borrow into account. The SerialAdder asks when both bits are equal, and needs a Not for this.
    So here it is easier to subtract than to add. There is no clock in it but the one that the flip-flop needs for signals that come every 4 generations.

    When B is larger than A, the last borrow is never paid. The difference is below zero then, and it would spoil the numbers that follow, as pairs of zeros change nothing. So after
    the highest bits there has to be a pair with a 1 on A alone. It pays the debt, and the answer to it is worth something too:

        D is 1    there was no debt, so A was at least as large as B
        D is 0    A was less, and the bits before are the difference and 2 to the power of n more, for n bits

    This is like adding 2 to the power of n to A before, to be on the safe side. Many processors tell it in the same way, with a carry that is 1 when nothing had to be borrowed.

    Most of them have no subtractor at all. They turn over all the bits of B, and add them and a 1 to A, as they have an adder anyway.
    """

    A: Input
    B: Input
    D: Output

    # The borrow.
    capacity = 1

    shapes = [
        # The Xor at the left finds out whether both bits differ, and tells it to the flip-flop in the middle and to the second Xor at the
        # right. B goes along the bottom to the flip-flop as well, whose loops keep it ready for signals that follow so fast.
        Composite(for_4),
        # The same with small Xor. B parts right behind its port, and goes around the first Xor and below all of it to the flip-flop.
        Composite(for_6),
    ]

    def __init__(self) -> None:
        self.borrow = False

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg borrow;
            assign D = A ^ B ^ borrow;
        """
        return Hardware([lines, flip_flops('borrow', '(A ^ B) ? B : borrow')], {'START': binary([self.borrow])})

    def logic(self) -> None:
        self.D = (self.A != self.B) != self.borrow
        if self.A != self.B:
            self.borrow = self.B
