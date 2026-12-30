class Nand:
    A: bool
    B: bool
    Y: bool

    def logic(self) -> None:
        self.Y = not (self.A and self.B)
