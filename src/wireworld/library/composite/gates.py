from wireworld.circuit import Circuit, Composite
from wireworld.element import Input, Output, Shape
from wireworld.library.basic import Nand, Not


def of_nand_and_not() -> Circuit:
    circuit = Circuit('AndOfNandAndNot')
    first, last = circuit.add(Nand), circuit.add(Not)
    circuit.add_input('A') >> first.A
    circuit.add_input('B') >> first.B
    first.Y >> last.A
    last.Y >> circuit.add_output('Y')
    return circuit


class And:
    A: Input
    B: Input
    Y: Output

    shapes = [
        Shape(
            """
            .+A+.....
            .+#++++++
            ++#++#+#Y
            +######++
            ++#++#+#+
            .++#+++#+
            ..++##+#+
            ..+#++#++
            ..+B++++.
            """,
            delay=10,
            period='5+',
        ),
        Composite(of_nand_and_not),
    ]

    def logic(self) -> None:
        self.Y = self.A and self.B
