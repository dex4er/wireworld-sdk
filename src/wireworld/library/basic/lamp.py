from wireworld.element import Input, Output, Shape


class Lamp:
    """A wire with a ring beside it, which shows whether a signal has gone through.

    The first signal puts an electron into the ring, where it stays. The next ones never put it out.
    The ring is only for the eyes, so logic() knows nothing of it.
    """

    A: Input
    Y: Output

    # The two cells between the wire and the ring cannot be one: when an electron of the ring keeps a signal
    # out, a cell next to both would take it from the wire one generation later and send it back.
    shapes = [
        Shape(
            """
            +++++++++
            A#######Y
            +++#+++++
            .++#+++..
            .+####++.
            .++#++#+.
            .+#+++#+.
            .+#+++#+.
            .++###++.
            ..+++++..
            """,
            delay=8,
            period='3+',
        ),
    ]

    def logic(self) -> None:
        self.Y = self.A
