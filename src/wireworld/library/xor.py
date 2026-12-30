class Xor:
    A: bool
    B: bool
    Y: bool

    def logic(self) -> None:
        self.Y = bool(self.A) != bool(self.B)
