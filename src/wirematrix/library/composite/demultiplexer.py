from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output, Shape
from wirematrix.library.basic import Nimply


def of_faster_gates() -> Circuit:
    circuit = Circuit('DemultiplexerOfFasterGates')
    select = circuit.add_input('S', at=(0, 3))
    a = circuit.add_input('A', at=(0, 6))
    first = circuit.add(Nimply, at=(2, 0), variant=1)
    second = circuit.add(Nimply, at=(15, 2), variant=1)

    a >> first.A
    select >> first.B
    a >> second.A
    first.Y >> second.B
    first.Y >> circuit.add_output('Y', at=(24, 1))
    second.Y >> circuit.add_output('Z', at=(24, 4))
    return circuit


class Demultiplexer:
    """A switch that sends a signal one of two ways: A goes to Y when S is 0, and to Z when S is 1.

    It is a Multiplexer the other way round, a railway switch where one track comes in and two go out. The way that is not chosen stays
    empty.

        S  A    Y  Z
        x  0    0  0    x is any
        0  1    1  0
        1  1    0  1

    It is for one thing that has many places to go to: a number for one of the registers, a key for one of the devices. With a
    Multiplexer at the other end of a wire, many calls share it, each in its turn. When A is always 1, only the place tells
    something, so it is a decoder, which turns a number into a signal on the wire of this number. Three of them make one with
    four outputs, and seven one with eight.

    In textbooks it is made of two And, one with S and the other one with not S. Here it is enough to stop signals:

        Y = A and not S    the signal, unless S sends it the other way
        Z = A and not Y    the signal, unless it has gone to Y

    So the second gate does not ask about S at all. A signal that is not on one way has to be on the other one, and it can never be
    on both or get lost. There is no clock in it, since nothing has to come out when nothing comes in.
    """

    symbol = 'DMUX'

    A: Input
    S: Input
    Y: Output
    Z: Output

    shapes = [
        # Two small gates of the kind of Nimply, one below the other. A parts behind its port. The upper way goes over a single cell below a bar, and
        # S lights the whole bar just before, so with three heads around that cell stays dark. What gets through goes to Y, and down to
        # another bar, where it stops the lower way in the same manner. The lower way is longer by just as much as that takes.
        # It works for signals at least 5 generations apart, as a bar needs time to get ready again.
        Shape(
            """
            ..+S+..
            .++#++.
            .+###+.
            +++#+++
            A+#+##Y
            +#++#++
            +#+###+
            +#++#++
            +#+#+#Z
            ++#+++.
            .+++...
            """,
            delay={'Y': 6, 'Z': 9},
            period='5+',
        ),
        # The same two gates in their larger shape, side by side, for signals that follow as fast as they can.
        Composite(of_faster_gates),
    ]

    verilog = """
        assign Y = A & ~S;
        assign Z = A & S;
    """

    def logic(self) -> None:
        self.Y = self.A and not self.S
        self.Z = self.A and self.S
