from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output, Shape
from wirematrix.library.basic import Nimply


def of_two_stops() -> Circuit:
    circuit = Circuit('AndOfTwoStops')
    a = circuit.add_input('A', at=(0, 4))
    b = circuit.add_input('B', at=(0, 9))
    stop = circuit.add(Nimply, at=(0, 1), variant=1)
    stopped = circuit.add(Nimply, at=(9, 0), variant=1)

    b >> stop.A
    a >> stop.B
    b >> stopped.A
    stop.Y >> stopped.B
    stopped.Y >> circuit.add_output('Y', at=(18, 2))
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
        # For signals that follow faster: the same of two Nimply. The first one makes the stop, "B and not A", and the second one is "B and not
        # the stop".
        Composite(of_two_stops),
        # For a rhythm of exactly 4: a stop, and before it a Not that makes the stop of A.
        Shape(
            """
            ..++++.........
            ..+##++........
            ..A++#++++++++.
            ..++###++*++*++
            ..++@+@##**#+@+
            ..+#+*@++*++#++
            ..++#+++@@@+++.
            +++++++++#++++.
            B########+###Y.
            ++++++++++++++.
            """,
            delay=13,
            period=4,
            facing={'A': 'W', 'Y': 'E'},
        ),
    ]

    verilog = 'assign Y = A & B;'

    def logic(self) -> None:
        self.Y = self.A and self.B
