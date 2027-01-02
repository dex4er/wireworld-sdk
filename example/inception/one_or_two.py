"""The gate that a cell with three neighbours needs: is there a head in one or two of them?"""

from wireworld import Input, Output, Shape


class OneOrTwo:
    """Y is 1 when one or two of the inputs are 1, but not when all three are.

    It looks as if one had to count for that. But "one or two out of three" is the same as "not all of them are equal", and for
    that it is enough to compare the one in the middle with both of the others:

        Y = (A xor B) or (B xor C)
    """

    A: Input
    B: Input
    C: Input
    Y: Output

    shapes = [
        # Two Xor and an Or in one piece, with B in the middle for both Xor. There is a bar of 4 cells above B and another one below. A
        # comes to the upper bar from above and lights all of it at once, so it goes on at the right end. B comes to three cells at the left
        # of both bars and goes on at the right ends too. When A and B come together, B lights these three cells at the moment
        # when A would light all the 4. They are tails then, and nothing goes on. The same happens below with C. Three heads leave
        # both bars dark, and one or two always leave a signal in one bar or in both. The cells before Y are an Or.
        # A SAT solver found this pattern.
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
    ]

    def logic(self) -> None:
        self.Y = self.A + self.B + self.C in (1, 2)
