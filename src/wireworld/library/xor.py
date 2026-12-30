class Xor:
    A: bool
    B: bool
    Y: bool

    def logic(self):
        self.Y = bool(self.A) != bool(self.B)
