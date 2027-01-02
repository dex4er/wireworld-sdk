from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output, Shape
from wirematrix.library.basic import Xor


def of_large_gates() -> Circuit:
    """The mix of both signals, and the two gates that take them apart."""
    circuit = Circuit('CrossOfLargeGates')
    a = circuit.add_input('A', at=(0, 8))
    b = circuit.add_input('B', at=(0, 20))
    middle = circuit.add(Xor, at=(2, 7), variant=2)
    upper = circuit.add(Xor, at=(13, 0), variant=2)
    lower = circuit.add(Xor, at=(13, 14), variant=2)

    a >> middle.A
    b >> middle.B
    a >> upper.A
    middle.Y >> upper.B
    middle.Y >> lower.A
    b >> lower.B
    lower.Y >> circuit.add_output('Y', at=(23, 21))
    upper.Y >> circuit.add_output('Z', at=(23, 7))
    return circuit


class Cross:
    """Two signals that change sides: Y has the one of A, and Z the one of B.

    In electronics one wire goes over the other, on another layer of the board or of the chip. WireWorld is flat, and
    where two wires meet, a signal runs into all of them. So a crossing has to be calculated. With M = A xor B:

        A xor M = B
        B xor M = A

    One Xor in the middle mixes both signals, and two more take them apart again, each one on the other side. It is
    the same trick that swaps two numbers without a third place to keep one of them. It costs three gates, so it pays
    to arrange a circuit in such a way that few wires have to cross.
    """

    A: Input
    B: Input
    Y: Output
    Z: Output

    passes = {'Y': 'A', 'Z': 'B'}

    shapes = [
        # Three small shapes of Xor, packed so tightly that they share their cells: the one in the middle at the left,
        # the two others at the right, above and below. The outer ways take A and B to them, as long as the way
        # through the middle, so that the signals meet. It works for signals at least 5 generations apart, as this
        # Xor.
        Shape(
            """
            ....++++....
            ...++##++...
            .+++#++#+++.
            ++##++####++
            A#++++#++##Z
            ++#+++####++
            +####++#+++.
            +#++###++...
            +####++#+++.
            ++#+++####++
            B#++++#++##Y
            ++##++####++
            .+++#++#+++.
            ...++##++...
            ....++++....
            """,
            delay=11,
            period='5+',
        ),
        # For signals that follow as fast as they can, three large shapes of Xor.
        Composite(of_large_gates),
        # For a rhythm of exactly 4, and four times smaller. Again three Xor, this time below each other: the one with the mix is at the top,
        # between A and B, and the two others are at the bottom, side by side, with the way of the mix between them. So A comes from the left and B
        # from the right, and they leave at the other sides. Two loops of 4 cells give an electron in each period, one
        # at the top and one at the bottom. It comes to a bar just before the next signals and stops the electrons that would go back to the
        # inputs, so the bar is ready in time. This is why it takes only signals that keep the rhythm of the loops.
        Shape(
            """
            ....+++....
            ...++#++...
            ...+#+*+...
            .++++@++++.
            .A+#+#+#+B.
            .+###+###+.
            .++*+++*++.
            ++@+#+#+@++
            +#++###++#+
            +#+++#+++#+
            +#++###++#+
            +#+#+#+#+#+
            +###+#+###+
            ++#++@++#++
            .Z++*+#++Y.
            .+.++#++.+.
            ....+++....
            """,
            delay=10,
            period=4,
            facing={'A': 'W', 'B': 'E', 'Y': 'E', 'Z': 'W'},
        ),
    ]

    def logic(self) -> None:
        self.Y = self.A
        self.Z = self.B
