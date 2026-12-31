from wireworld.circuit import Circuit, Composite
from wireworld.element import Input, Output, Shape
from wireworld.library.basic import Xor


def of_xors() -> Circuit:
    """The mix of both signals, and the two gates that take them apart."""
    circuit = Circuit('CrossOfXors', period=4)
    a, b = circuit.add_input('A'), circuit.add_input('B')
    middle, upper, lower = (circuit.add(Xor) for _ in range(3))
    a >> middle.A
    b >> middle.B
    a >> upper.A
    middle.Y >> upper.B
    middle.Y >> lower.A
    b >> lower.B
    lower.Y >> circuit.add_output('Y')
    upper.Y >> circuit.add_output('Z')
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
        # For signals that follow faster, the same of three large shapes of Xor.
        Composite(of_xors),
    ]

    def logic(self) -> None:
        self.Y = self.A
        self.Z = self.B
