from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output, Shape
from wirematrix.library.basic import Or, Xor


def of_faster_gates() -> Circuit:
    circuit = Circuit('NotAllEqualOfFasterGates')
    a = circuit.add_input('A', at=(0, 1))
    b = circuit.add_input('B', at=(0, 10))
    c = circuit.add_input('C', at=(0, 19))
    upper = circuit.add(Xor, at=(1, 0), variant=1)
    lower = circuit.add(Xor, at=(1, 10), variant=1)
    both = circuit.add(Or, at=(9, 9))

    a >> upper.A
    b >> upper.B
    b >> lower.A
    c >> lower.B
    upper.Y >> both.A
    lower.Y >> both.B
    both.Y >> circuit.add_output('Y', at=(14, 10))
    return circuit


class NotAllEqual:
    """Y is 1 when the inputs are not all the same, so when one or two of the three are 1.

        ones    0  1  2  3
        Y       0  1  1  0

    It watches over three things that should agree. An aeroplane has three computers that calculate the same, and when one of them
    gives something else, this gate raises the alarm. It also tells whether a number of three bits is anything but the lowest or the
    highest one.

    Nothing has to be counted for that. When the three are not all the same, the one in the middle differs from at least one of the
    others:

        Y = (A xor B) or (B xor C)

    WireWorld itself has such a rule: a conductor gets light from one or two heads around it, and not from three. So this is the gate
    for a cell of a wire with three neighbours.
    """

    A: Input
    B: Input
    C: Input
    Y: Output

    symbol = '=\\'

    shapes = [
        # Two Xor and an Or in one piece, with B in the middle for both Xor. There is a bar of 4 cells above B and another one below. A
        # comes to the upper bar from above and lights all of it at once, so it goes on at the right end. B comes to three cells at the left
        # of both bars and goes on at the right ends too. When A and B come together, B lights these three cells at the moment
        # when A would light all the 4. They are tails then, and nothing goes on. The same happens below with C. Three signals leave
        # both bars dark, and one or two always leave a signal in one bar or in both. The cells before Y are the Or.
        Shape(
            """
            +A++++
            ###+++
            #+##++
            ####++
            +#++#+
            B++##Y
            +#++#+
            ####++
            #+##++
            ###+++
            +C++++
            """,
            delay=5,
            period='6+',
        ),
        # For signals 4 generations apart the same gates one by one, both Xor in the shape for 4 and the Or at their end.
        Composite(of_faster_gates),
    ]

    verilog = 'assign Y = (A ^ B) | (B ^ C);'

    def logic(self) -> None:
        self.Y = not self.A == self.B == self.C
