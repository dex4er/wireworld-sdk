from wireworld.element import Input, Output, Shape


class FlipFlopRS:
    """A memory of one bit. Q stays on after a signal on S, until one comes on R.

    A gate forgets, a flip-flop remembers: S (set) turns it on, R (reset) turns it off, and without them it stays as
    it was. When both come together, R wins. It notes that something has happened until someone deals with it, and
    with a few gates before it, it becomes a cell of a register.

    What it remembers is an electron in a loop, and in each round a signal leaves on Q. So it has a rhythm, as long as
    the loop, and S and R have to keep it.

    S comes in through a bar of three cells, one of which is in the loop. The cell of the loop behind it sees three
    heads and stays dark, so the electron starts in one direction only. R lights another bar in the moment when the
    electron passes its middle, and the electron is gone. Q leaves the loop just behind that bar, or there would be
    one signal more after each reset. The wire of S is bent, so that both signals meet the electron at the same time.
    """

    S: Input
    R: Input
    Q: Output

    shapes = [
        # A loop of 4 cells. In such a short round the bar of R would not be ready again: the electron that passes
        # lights it too, and too late for the next signal. So a second loop, at the right of the wire of R, lights it
        # in each round a moment earlier.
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
        # A loop of 6 cells. The bar has time enough, so there is no second loop, and it is empty when it is off.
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
