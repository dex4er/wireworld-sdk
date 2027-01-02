from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output
from wirematrix.library.basic import Nimply, Xor


def of_small_gates() -> Circuit:
    circuit = Circuit('MultiplexerOfSmallGates')
    a = circuit.add_input('A', at=(0, 2))
    b = circuit.add_input('B', at=(0, 9))
    select = circuit.add_input('S', at=(2, 0), facing='N')
    differ = circuit.add(Xor, at=(0, 3))
    change = circuit.add(Nimply, at=(7, 1), orientation='m180')
    chosen = circuit.add(Xor, at=(10, 5))

    a >> differ.A
    b >> differ.B
    differ.Y >> change.A
    select >> change.B
    change.Y >> chosen.A
    b >> chosen.B
    chosen.Y >> circuit.add_output('Y', at=(16, 7))
    return circuit


def of_faster_gates() -> Circuit:
    circuit = Circuit('MultiplexerOfFasterGates')
    a = circuit.add_input('A', at=(0, 3))
    b = circuit.add_input('B', at=(0, 13))
    select = circuit.add_input('S', at=(1, 0), facing='N')
    differ = circuit.add(Xor, at=(1, 3), variant=1)
    change = circuit.add(Nimply, at=(10, 1), variant=1)
    chosen = circuit.add(Xor, at=(19, 2), variant=1)

    a >> differ.A
    b >> differ.B
    differ.Y >> change.A
    select >> change.B
    change.Y >> chosen.A
    b >> chosen.B
    chosen.Y >> circuit.add_output('Y', at=(28, 7))
    return circuit


def of_fastest_gates() -> Circuit:
    circuit = Circuit('MultiplexerOfFastestGates')
    a = circuit.add_input('A', at=(0, 5))
    b = circuit.add_input('B', at=(0, 7))
    select = circuit.add_input('S', at=(14, 0), facing='N')
    differ = circuit.add(Xor, at=(2, 0), variant=2)
    change = circuit.add(Nimply, at=(14, 4), variant=1)
    chosen = circuit.add(Xor, at=(23, 1), variant=2)

    a >> differ.A
    b >> differ.B
    differ.Y >> change.A
    select >> change.B
    change.Y >> chosen.A
    b >> chosen.B
    chosen.Y >> circuit.add_output('Y', at=(33, 8))
    return circuit


class Multiplexer:
    """A switch that a signal turns: Y is A when S is 0, and B when S is 1.

    It is what a railway switch is for trains: two tracks come in, one goes out, and S sets the points.

        S  A  B    Y
        0  0  x    0
        0  1  x    1    x is any
        1  x  0    0
        1  x  1    1

    Wherever a circuit has to take one of two things, there is a multiplexer: a register that keeps the old number or takes a new one, a
    processor that adds either a number from the memory or one from a register, a phone line that carries many calls in turns. Three of them make one
    with four inputs, and seven one with eight.

    In textbooks it is made of an And for each input, and S opens one of them and closes the other one. Here it asks a different question:
    what has to be changed in B to get A?

        A xor B                      the change that makes A of B
        (A xor B) and not S          the same, unless S forbids it
        B xor ((A xor B) and not S)  A when the change is made, and B when it is not

    It has as many gates as the one with two And and an Or, but no Not, and each signal of S is needed only once. No wires cross in it, and S comes from
    the outside and not from between A and B. There is no clock in it either, since nothing has to come out when nothing comes in.

    A logic made of a few gates may give a short wrong pulse when S changes, a "glitch", as the ways through it are not equally long. Here
    all the signals of a period meet exactly, so it changes from one input to the other one between two signals.
    """

    symbol = 'MUX'

    A: Input
    B: Input
    S: Input
    Y: Output

    shapes = [
        # The Xor at the left finds the change, and the one at the right makes it. B goes to both of them along the bottom. The
        # gate at the top, between them, is where S stops the change. It works for signals at least 5 generations apart, as its gates.
        Composite(of_small_gates),
        # The same for signals 4 generations apart, with the second shape of Xor.
        Composite(of_faster_gates),
        # And with the largest one, for signals that follow as fast as they can.
        Composite(of_fastest_gates),
    ]

    verilog = 'assign Y = S ? B : A;'

    def logic(self) -> None:
        self.Y = self.B if self.S else self.A
