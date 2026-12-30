from wireworld.circuit import Circuit, Composite
from wireworld.element import Input, Output, Shape
from wireworld.library.basic import Xor


def of_xors() -> Circuit:
    """With M = A xor B, A xor M is B, and B xor M is A."""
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
    """Two signals that change sides: Y has the one of A, and Z the one of B."""

    A: Input
    B: Input
    Y: Output
    Z: Output

    shapes = [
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
        Composite(of_xors),
    ]

    def logic(self) -> None:
        self.Y = self.A
        self.Z = self.B
