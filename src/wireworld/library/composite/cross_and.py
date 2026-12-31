from wireworld.circuit import Circuit, Composite
from wireworld.element import Input, Output
from wireworld.library.basic import AndNot, Xor


def of_large_gates() -> Circuit:
    circuit = Circuit('CrossAndOfLargeGates')
    a = circuit.add_input('A', at=(0, 14))
    b = circuit.add_input('B', at=(4, 13), facing='N')
    mix = circuit.add(Xor, at=(1, 19), orientation='m270', variant=1)
    back = circuit.add(Xor, at=(18, 15), orientation='m180', variant=1)
    both = circuit.add(AndNot, at=(15, 28), variant=1)

    a >> mix.A
    b >> mix.B
    mix.Y >> back.A
    b >> back.B
    a >> both.A
    mix.Y >> both.B
    back.Y >> circuit.add_output('Z', at=(29, 22))
    both.Y >> circuit.add_output('Y', at=(29, 29))
    return circuit


def of_small_gates() -> Circuit:
    circuit = Circuit('CrossAndOfSmallGates')
    a = circuit.add_input('A', at=(-2, 18))
    b = circuit.add_input('B', at=(3, 8), facing='N')
    mix = circuit.add(Xor, at=(-2, 11), orientation='m180')
    back = circuit.add(Xor, at=(8, 9), orientation='r90')
    both = circuit.add(AndNot, at=(6, 16), orientation='m180')

    a >> mix.A
    b >> mix.B
    mix.Y >> back.B
    b >> back.A
    a >> both.A
    mix.Y >> both.B
    back.Y >> circuit.add_output('Z', at=(13, 18))
    both.Y >> circuit.add_output('Y', at=(11, 20), facing='S')
    return circuit


class CrossAnd:
    """A goes across the wire of B and comes out on Z, and on its way it decides whether B passes: Y is 1 when both are 1.

    One signal often gives an order to many wires at once: "now all of you". A row of a memory is read like this, a
    register that puts its number on a common wire, or a switch that chooses one of many sources. The signal goes along a row
    of gates, and at each of them the wire with the data goes through:

              D1        D0
              |         |
        A --> & ------> & --> on to the next ones
              |         |

        A  B    Z  Y
        0  0    .  .
        0  1    .  .
        1  0    1  .
        1  1    1  1

    On paper it is only a gate and a wire that goes on. In a flat world the wire of A would cut the one of B, so each place
    in the row would need a Cross and an And. Together they are cheaper than one after the other, as the first Xor of the
    crossing knows already what the gate has to know. With M = A xor B:

        M xor B        = A
        A and not M    = A and B

    So there are three gates: two Xor, and an AndNot in the place of the third one of the Cross and of the whole And.
    """

    A: Input
    B: Input
    Y: Output
    Z: Output

    passes = {'Z': 'A'}

    shapes = [
        # The mix is made at the left and goes to the right between the two other gates. At the top right it meets B again and
        # gives A back, and at the bottom it stops A, unless B was there too. A and Z are in the same row, and B and Y at the top and
        # at the bottom, so that a row of these needs only straight wires. It works for signals at least 5 generations
        # apart, as its gates.
        Composite(of_small_gates),
        # The same, with the large shapes of the gates for signals that follow faster.
        Composite(of_large_gates),
    ]

    def logic(self) -> None:
        self.Y = self.A and self.B
        self.Z = self.A
