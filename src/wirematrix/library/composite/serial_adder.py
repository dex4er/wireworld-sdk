from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output
from wirematrix.hardware import Hardware, binary, flip_flops
from wirematrix.library.basic import FlipFlopD, Not, Xor


def for_4() -> Circuit:
    circuit = Circuit('SerialAdderFor4', period=4)
    a = circuit.add_input('A', at=(0, 2))
    b = circuit.add_input('B', at=(0, 10))
    different = circuit.add(Xor, at=(2, 6), variant=1)
    equal = circuit.add(Not, at=(13, 7))
    carry = circuit.add(FlipFlopD, at=(19, 0))
    total = circuit.add(Xor, at=(30, 10), orientation='r270', variant=3)

    a >> different.A
    b >> different.B
    a >> carry.D
    different.Y >> equal.A
    equal.Y >> carry.C
    different.Y >> total.A
    carry.Q >> total.B
    total.Y >> circuit.add_output('S', at=(39, 13))
    return circuit


def for_6() -> Circuit:
    circuit = Circuit('SerialAdderFor6', period=6)
    a = circuit.add_input('A', at=(-1, -1))
    b = circuit.add_input('B', at=(-1, 4))
    different = circuit.add(Xor, at=(0, 0))
    equal = circuit.add(Not, at=(0, -9), orientation='m90')
    carry = circuit.add(FlipFlopD, at=(10, -14))
    total = circuit.add(Xor, at=(18, -9), orientation='m90')

    a >> different.A
    b >> different.B
    a >> carry.D
    different.Y >> equal.A
    equal.Y >> carry.C
    different.Y >> total.A
    carry.Q >> total.B
    total.Y >> circuit.add_output('S', at=(23, -9))
    return circuit


class SerialAdder:
    """Adds two numbers bit by bit. A and B get a pair of bits in each period, the lowest one first, and S gives the sum.

    A single adder is enough for numbers of any length, when their bits come one after another. All it has to
    remember is the carry from one pair of bits to the next one. In a chain of full adders the carry goes from gate to
    gate, and with a single one it would have to go around through all of them before the next bits may come. Here it
    does not have to, as each pair of bits says by itself what to do with it:

        A  B    carry to the next bits
        0  0    none
        1  1    there is one
        0  1    the same as before
        1  0    the same as before

    So when both bits are equal, the carry is just as they are, and otherwise nothing changes. This is what a D
    flip-flop does, with A on D and "A and B are equal" on C. An Xor compares both bits, and a Not after it gives the
    signal to take the new carry. A second Xor adds the old carry to the result of the first one.

    It is the adder of the Wireworld computer by David Moore and Mark Owen, which has a flip-flop with two gates to
    set and to clear it. In WireWorld the gain is large: the bits may follow each other as fast as the signals of the
    flip-flop, every 4 or 6 generations, however long the way through the gates is.

    Nothing marks the end of a number. After the highest bits there has to be a pair of zeros, which takes the last
    carry and leaves none for the numbers that follow. In the same way, a pause between two bits is a pair of zeros
    too, so the bits have to come in each period.
    """

    A: Input
    B: Input
    S: Output

    # The carry.
    capacity = 1

    shapes = [
        # The two large things, at the left and at the right, are the Xor for signals that follow so fast. The flip-flop
        # between them takes the carry from B, which is just as good, as it takes it when B is the same as A.
        Composite(for_4),
        # The same with small Xor. The flip-flop is in the middle, and the wire that goes over it from the left brings A.
        Composite(for_6),
    ]

    def __init__(self) -> None:
        self.carry = False

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg carry;
            assign S = A ^ B ^ carry;
        """
        return Hardware([lines, flip_flops('carry', '(A & B) | (carry & (A | B))')], {'START': binary([self.carry])})

    def logic(self) -> None:
        self.S = (self.A != self.B) != self.carry
        if self.A == self.B:
            self.carry = self.A
