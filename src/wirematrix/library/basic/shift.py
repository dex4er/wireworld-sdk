from dataclasses import replace

from wirematrix.element import Element, Input, Output, Period
from wirematrix.hardware import Hardware, binary, flip_flops
from wirematrix.wire import WIRE_PERIOD

from .delay import Delay


class Shift:
    """A shift register: each bit of A comes out on Y so many periods later. Shift(3, period=6) keeps 3 bits.

    The usual one is a row of flip-flops, and with each tick of the clock every bit moves to the next one. It makes a
    signal wait for whole steps, and what comes out belongs to an earlier step than what comes in.

    In WireWorld a wire does this by itself, as it holds all the signals that are on their way. So this is a Delay as long
    as all the periods together. The difference is in what it is for. A Delay lets a signal meet another one of the same
    step, and wires that are made equal do the same. This one is late on purpose, and the signal meets those of a later
    step.
    """

    A: Input
    Y: Output

    # What comes out depends only on the signals of earlier periods, and it is another bit in each of them.
    registered = True
    moving = True

    def __init__(self, bits: int, period: int) -> None:
        if bits < 1:
            raise ValueError(f'a shift register keeps at least 1 bit, not {bits}')
        if period < WIRE_PERIOD:
            raise ValueError(f'the bits need at least {WIRE_PERIOD} generations each, not {period}')
        wire = Delay(bits * period).element.variants[0]
        self.element = Element('Shift', [replace(wire, delay={'Y': 0}, period=Period(period, period), clocked=True)])
        self.kept = [False] * bits
        self.capacity = bits

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg [BITS-1:0] kept;
            assign Y = kept[0];
        """
        return Hardware(
            [lines, flip_flops('kept', '{A, kept} >> 1')], {'BITS': self.capacity, 'START': binary(self.kept)}
        )

    def logic(self) -> None:
        self.Y = self.kept.pop(0)
        self.kept.append(self.A)
