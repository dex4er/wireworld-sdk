from wireworld.element import Input, Output, Shape


class FlipFlopRS:
    """Q stays on after a signal on S, until one comes on R. R wins when both come together."""

    S: Input
    R: Input
    Q: Output

    shapes = [
        Shape(
            """
            ...++++++.
            ++++#++@++
            R####@*+#+
            ++++#++#++
            ..+###+++.
            ..++#+++++
            .++#+####Q
            ++###+++++
            +#+#++....
            +#+++.....
            +#+.......
            S++.......
            ++........
            """,
            delay=11,
            period=4,
        ),
        Shape(
            """
            +++++..
            R###++.
            ++++#++
            ..+###+
            ..++#++
            ..+#+#Q
            .++#+#+
            ++###++
            +#+#++.
            +#+++..
            S++....
            ++.....
            """,
            delay=8,
            period=6,
        ),
    ]

    def logic(self) -> None:
        self.Q = (self.Q or self.S) and not self.R
