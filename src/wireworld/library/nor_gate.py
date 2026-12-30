class Nor:
    A: bool
    B: bool
    Y: bool

    def logic(self) -> None:
        self.Y = not (self.A or self.B)
