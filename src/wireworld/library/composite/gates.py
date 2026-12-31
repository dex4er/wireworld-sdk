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
    """Y is 1 when both A and B are 1.

    It asks for two conditions at once. Its other use is a gate in the literal sense: B passes while A is there, and
    is stopped otherwise. So it chooses who may use a wire, or lets a signal through only at the time of the clock.

    In WireWorld a cell cannot tell two heads from one, so two signals that meet do not add up to anything. What is
    easy is to stop one with another, and And has to be made of that: twice, as a stop that is itself stopped.
    """

    A: Input
    B: Input
    Y: Output

    symbol = '&'

    shapes = [
        # B goes two ways. The long one, at the right, leads to Y. The short one lights a bar beside the end of the
        # long one just in time to stop the signal there, so B alone never gets out. A takes the wire of the short way
        # a moment earlier, and cells that an electron has just left cannot light up. So the stop does not come, and B
        # gets to Y. A alone ends at the bar. It works for signals at least 5 generations apart.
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
        # For signals that follow faster: a Nand, and a Not after it. It is much larger, and has a rhythm of its own.
        Composite(of_nand_and_not),
    ]

    def logic(self) -> None:
        self.Y = self.A and self.B
