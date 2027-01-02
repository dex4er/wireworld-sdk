from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output
from wirematrix.library.basic import Nimply

from .demultiplexer import Demultiplexer


def of_switches() -> Circuit:
    circuit = Circuit('DecoderOfSwitches')
    enable = circuit.add_input('E', at=(0, 8))
    a1 = circuit.add_input('A1', at=(0, 17))
    a0 = circuit.add_input('A0', at=(0, 19))
    number = circuit.add(Demultiplexer, at=(1, 7), orientation='m180', variant=0)
    three = circuit.add(Demultiplexer, at=(7, 0), orientation='m180', variant=0)
    two = circuit.add(Demultiplexer, at=(14, 1), orientation='m180', variant=0)
    last = circuit.add(Demultiplexer, at=(22, 3), orientation='m180', variant=0)

    a1 >> number.A
    a0 >> number.S
    enable >> three.A
    number.Z >> three.S
    three.Y >> two.A
    number.Y >> two.S
    two.Y >> last.A
    a0 >> last.S
    last.Y >> circuit.add_output('Y0', at=(28, 9))
    last.Z >> circuit.add_output('Y1', at=(28, 5))
    two.Z >> circuit.add_output('Y2', at=(28, 2))
    three.Z >> circuit.add_output('Y3', at=(28, 0))
    return circuit


def of_faster_gates() -> Circuit:
    circuit = Circuit('DecoderOfFasterGates')
    enable = circuit.add_input('E', at=(0, 6))
    a1 = circuit.add_input('A1', at=(0, 17))
    a0 = circuit.add_input('A0', at=(0, 23))
    is_two = circuit.add(Nimply, at=(2, 16), orientation='m180', variant=1)
    is_three = circuit.add(Nimply, at=(12, 15), orientation='m180', variant=1)
    below_three = circuit.add(Nimply, at=(21, 8), orientation='m180', variant=1)
    below_two = circuit.add(Nimply, at=(33, 11), orientation='m180', variant=1)
    zero = circuit.add(Nimply, at=(44, 16), orientation='m180', variant=1)
    one = circuit.add(Nimply, at=(53, 16), orientation='m180', variant=1)
    two = circuit.add(Nimply, at=(50, 7), orientation='m180', variant=1)
    three = circuit.add(Nimply, at=(39, 1), orientation='m180', variant=1)

    a1 >> is_two.A
    a0 >> is_two.B
    a1 >> is_three.A
    is_two.Y >> is_three.B
    enable >> below_three.A
    is_three.Y >> below_three.B
    below_three.Y >> below_two.A
    is_two.Y >> below_two.B
    below_two.Y >> zero.A
    a0 >> zero.B
    below_two.Y >> one.A
    zero.Y >> one.B
    below_three.Y >> two.A
    below_two.Y >> two.B
    enable >> three.A
    below_three.Y >> three.B
    zero.Y >> circuit.add_output('Y0', at=(62, 25))
    one.Y >> circuit.add_output('Y1', at=(62, 22))
    two.Y >> circuit.add_output('Y2', at=(62, 9))
    three.Y >> circuit.add_output('Y3', at=(62, 2))
    return circuit


class Decoder:
    """It turns an address into a place: a signal of E comes out on the wire whose number is on A1 and A0.

        E  A1  A0    Y0  Y1  Y2  Y3
        0  x   x     0   0   0   0    x is any
        1  0   0     1   0   0   0
        1  0   1     0   1   0   0
        1  1   0     0   0   1   0
        1  1   1     0   0   0   1

    A number of n bits is short, and 2 to the power of n things need a wire each. Wherever a processor calls one of many things by its number, there is a
    decoder between them: it chooses a cell of a memory, a register, a device, or what an instruction has to do. E, "enable", says when. For a memory it is the
    order to write, and without it no cell changes. It also makes larger decoders of small ones: the one that chooses among them gives each its E.

    In textbooks each output has an And of its own that asks for its number, as Y2 = E and A1 and not A0. Then each bit of the address has to come to all the
    gates, and these wires cross. A tree of three Demultiplexer needs a single crossing, as A0 has to come to both of them at the end.

    Here nothing crosses. The signal of E goes along a row of points, as a train that is asked at each of them whether it gets off:

        A1, A0 --> [ is it 3? is it 2? ]
                         |        |      A0
                         v        v      v
        E ------------> 3? ----> 2? --> 1? ----> Y0
                         |        |      |
                         v        v      v
                         Y3       Y2     Y1

    The first two questions are answered at once, by the same switch: A1 goes to "it is 3" with A0, and to "it is 2" without it. The last question is A0 itself,
    since only 0 and 1 have come so far. So there are four Demultiplexer in place of three, and no Cross, which is larger than one of them. All the four outputs come in the order of
    their numbers.

    A signal that gets off is not on the way any more, so there is never one on two wires. There is no clock in it, since nothing comes out without E.
    """

    symbol = 'X/Y'

    A0: Input
    A1: Input
    E: Input
    Y0: Output
    Y1: Output
    Y2: Output
    Y3: Output

    shapes = [
        # The small Demultiplexer, all of them upside down, as the answers come from below. The one at the bottom left looks at the address, and the
        # other three stand in a row above it. What gets off leaves at the top, and goes over the ones that follow. It works for signals at least 5 generations
        # apart, as its gates.
        Composite(of_switches),
        # The same for signals that follow as fast as they can. The eight gates of the four Demultiplexer are placed one by one here, as the large
        # ones are long, and a row of them would be more than half as long again.
        Composite(of_faster_gates),
    ]

    verilog = "assign {Y3, Y2, Y1, Y0} = {3'b000, E} << {A1, A0};"

    def logic(self) -> None:
        number = 2 * self.A1 + self.A0
        self.Y0, self.Y1, self.Y2, self.Y3 = (self.E and number == place for place in range(4))
