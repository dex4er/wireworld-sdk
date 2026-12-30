from wireworld.element import Input, Output, Shape


class Not:
    A: Input
    Y: Output

    shapes = [
        Shape(
            """
            ..+++.
            +++#++
            +##+*+
            A#+@++
            +###+.
            ++#+++
            .++*@Y
            ..++++
            """,
            delay=5,
            period=4,
        ),
        Shape(
            """
            +++++++
            +#+##*@
            A##++++
            +#+#++.
            +++@#++
            .+*++#+
            .++##++
            ..++++.
            """,
            delay=6,
            period=6,
            at={'Y': (6, 1)},
        ),
    ]

    def logic(self) -> None:
        self.Y = not self.A


class Or:
    A: Input
    B: Input
    Y: Output

    shapes = [
        Shape(
            """
            ++A++
            +###Y
            ++B++
            """,
            delay=2,
            period='3+',
        ),
    ]

    def logic(self) -> None:
        self.Y = self.A or self.B


class Xor:
    A: Input
    B: Input
    Y: Output

    shapes = [
        Shape(
            """
            ++A++++
            +####++
            +#++##Y
            +####++
            ++B++++
            """,
            delay=4,
            period='5+',
        ),
        Shape(
            """
            ....++++....
            ...++##++++.
            ..++#++#+#++
            ..+#++###+#+
            +++#+#+##+#+
            A#+#++##++#+
            ++#++++#++#+
            +######++##Y
            ++#++++#++#+
            B#+#++##++#+
            +++#+#+##+#+
            ..+#++###+#+
            ..++#++#+#++
            ...++##++++.
            ....++++....
            """,
            delay=16,
            period='3+',
        ),
    ]

    def logic(self) -> None:
        self.Y = self.A != self.B


class Nand:
    A: Input
    B: Input
    Y: Output

    shapes = [
        Shape(
            """
            ..+++.
            +++#++
            +##+*+
            A#+@++
            +###+.
            ++#+++
            +***@Y
            ++#+++
            +###+.
            B#+@++
            +##+*+
            +++#++
            ..+++.
            """,
            delay=5,
            period=4,
        ),
        Shape(
            """
            ..++++.
            .++##++
            .+*++#+
            +++@#++
            +#+#++.
            A##++..
            +#+#++.
            ++++#++
            ..+***@
            ++++#++
            +#+#++.
            B##++..
            +#+#++.
            +++@#++
            .+*++#+
            .++##++
            ..++++.
            """,
            delay=6,
            period=6,
            at={'Y': (6, 8)},
        ),
    ]

    def logic(self) -> None:
        self.Y = not (self.A and self.B)


class Nor:
    A: Input
    B: Input
    Y: Output

    shapes = [
        Shape(
            """
            ++..+++.
            A++++@++
            +#+@*+#+
            ###@+#++
            +#+@**+.
            B+++@+++
            ++.++##Y
            ....++++
            """,
            delay=7,
            period=4,
        ),
        Shape(
            """
            ++........
            A+++++++++
            +#++@+@##Y
            ####@*++++
            +#++@+#++.
            B+++++##++
            ++..+#++*+
            ....++#@++
            .....++++.
            """,
            delay=9,
            period=6,
        ),
    ]

    def logic(self) -> None:
        self.Y = not (self.A or self.B)
