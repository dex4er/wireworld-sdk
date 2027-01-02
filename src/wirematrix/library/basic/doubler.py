from wirematrix.element import Input, Output, Shape
from wirematrix.hardware import Hardware


class Doubler:
    """Makes two signals of each one, so that they follow each other every 3 generations and not every 6.

    A frequency doubler is an old trick of electronics: a signal is put together with its own copy that comes half a
    period later. A flip-flop here has a loop of 6 cells, so it cannot give more than a signal every 6 generations. A
    wire holds twice as many, as an electron needs only 3 cells: a head, a tail and one that rests.
    """

    A: Input
    Y: Output

    shapes = [
        # The signal parts at the bottom. One half goes straight up along the right side, and the other one around the left
        # side, which is 3 cells longer. They meet at the bar of 3 cells, as in an Or: the half that is first lights
        # the bar, and then too many cells are lit around the end of the other way for it to go back there.
        Shape(
            """
            ...##...
            ..#..#..
            ..#.###Y
            ..#..#..
            ..###...
            .#......
            A.......
            """,
            delay=7,
            period=3,
            facing={'A': 'S'},
        ),
    ]

    def __init__(self) -> None:
        self.before = False

    # The second signal still belongs to the same period.
    verilog = Hardware('assign Y = A;', often=True)

    def logic(self) -> None:
        self.Y = self.A or self.before
        self.before = self.A
