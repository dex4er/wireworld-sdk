from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output
from wirematrix.library.basic import Nimply, Or, Xor


def of_small_gates() -> Circuit:
    circuit = Circuit('PriorityEncoderOfSmallGates')
    d3 = circuit.add_input('D3', at=(0, 0))
    d2 = circuit.add_input('D2', at=(0, 6))
    d1 = circuit.add_input('D1', at=(0, 16))
    d0 = circuit.add_input('D0', at=(0, 19))
    differ = circuit.add(Xor, at=(0, 1))
    low = circuit.add(Or, at=(0, 10))
    two = circuit.add(Nimply, at=(8, 4), orientation='m180')
    some = circuit.add(Or, at=(9, 12))
    high = circuit.add(Or, at=(13, 1))
    odd = circuit.add(Nimply, at=(14, 9), orientation='m180')
    valid = circuit.add(Or, at=(13, 15))

    d3 >> differ.A
    d2 >> differ.B
    d2 >> low.A
    d1 >> low.B
    differ.Y >> two.A
    d3 >> two.B
    differ.Y >> some.A
    low.Y >> some.B
    d3 >> high.A
    two.Y >> high.B
    some.Y >> odd.A
    two.Y >> odd.B
    some.Y >> valid.A
    d0 >> valid.B
    high.Y >> circuit.add_output('A1', at=(18, 2))
    odd.Y >> circuit.add_output('A0', at=(18, 12))
    valid.Y >> circuit.add_output('V', at=(18, 17))
    return circuit


def of_faster_gates() -> Circuit:
    circuit = Circuit('PriorityEncoderOfFasterGates')
    d3 = circuit.add_input('D3', at=(0, 4))
    d2 = circuit.add_input('D2', at=(0, 14))
    d1 = circuit.add_input('D1', at=(0, 24))
    d0 = circuit.add_input('D0', at=(0, 27))
    differ = circuit.add(Xor, at=(1, 4), variant=1)
    low = circuit.add(Or, at=(9, 20), orientation='r270')
    two = circuit.add(Nimply, at=(12, 5), variant=1)
    some = circuit.add(Or, at=(6, 16))
    high = circuit.add(Or, at=(21, 4))
    odd = circuit.add(Nimply, at=(18, 12), orientation='r90', variant=1)
    valid = circuit.add(Or, at=(15, 19), orientation='r270')

    d3 >> differ.A
    d2 >> differ.B
    d2 >> low.A
    d1 >> low.B
    differ.Y >> two.A
    d3 >> two.B
    differ.Y >> some.A
    low.Y >> some.B
    d3 >> high.A
    two.Y >> high.B
    some.Y >> odd.A
    two.Y >> odd.B
    some.Y >> valid.A
    d0 >> valid.B
    high.Y >> circuit.add_output('A1', at=(26, 9))
    odd.Y >> circuit.add_output('A0', at=(26, 21))
    valid.Y >> circuit.add_output('V', at=(26, 25))
    return circuit


class PriorityEncoder:
    """It turns a place into a number: A1 and A0 tell which one of the four inputs has a signal. When there are more, the highest one wins.

        D3  D2  D1  D0    A1  A0  V
        0   0   0   0     0   0   0
        0   0   0   1     0   0   1
        0   0   1   x     0   1   1    x is any
        0   1   x   x     1   0   1
        1   x   x   x     1   1   1

    It is a Decoder the other way round. Four things that may call at any time need a wire each, and whoever listens wants to know which one it is: the keys of a
    keyboard, the floors of a lift, the devices of a computer that ask its processor for a moment, which is called an interrupt. They do not wait for each other, so
    there has to be an order in which they are heard. V, "valid", is 1 when anybody calls at all. Without it, a call of 0 would look the same as silence.

    In textbooks each output is a formula of its own:

        A1 = D3 or D2
        A0 = D3 or (D1 and not D2)
        V  = D3 or D2 or D1 or D0

    D3 and D2 go to both halves of the number then, so their wires cross. Here the question is whether the highest one is 2, and the rest follows from the answer:

        two  = (D3 xor D2) and not D3    when only one of both calls, and it is not 3
        some = D1 or D2 or (D3 xor D2)   anybody but 0
        A1 = D3 or two
        A0 = some and not two            1 and 3 are the odd ones
        V  = D0 or some

    So D3 has to be known only at the top, and the lower half hears of it from the Xor. These are 7 gates and not 6, but no wires cross, and the inputs are in the order of
    their numbers. There is no clock in it, since nothing comes out when nobody calls.

    All the three outputs belong to the same signals. While a call comes and goes, the number is never a mix of two calls, as it may be for a moment in electronics, where one gate is faster than
    another one.
    """

    symbol = 'HPRI/BIN'

    D0: Input
    D1: Input
    D2: Input
    D3: Input
    A0: Output
    A1: Output
    V: Output

    shapes = [
        # The Xor is at the top left, and the gate that finds the 2 behind it. Its answer goes up to A1, and down to the gate that lets through
        # only the odd ones. The three Or in the lower half collect all the calls. It works for signals at least 5 generations apart, as its gates.
        Composite(of_small_gates),
        # The same with the second shapes of Xor and Nimply, for signals 4 generations apart.
        Composite(of_faster_gates),
    ]

    verilog = """
        assign A1 = D3 | D2;
        assign A0 = D3 | (D1 & ~D2);
        assign V = D3 | D2 | D1 | D0;
    """

    def logic(self) -> None:
        self.A1 = self.D3 or self.D2
        self.A0 = self.D3 or (self.D1 and not self.D2)
        self.V = self.D3 or self.D2 or self.D1 or self.D0
