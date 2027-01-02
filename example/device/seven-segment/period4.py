"""The counter of circuit.py with signals 4 generations apart in place of 6, to compare them.

It shows the same digits, and they do not change any faster. The display looks at the number every 64 generations and not every 96, but most of the
time goes to the light, which moves by one cell in a generation in both of them. The bars are darker: here every fourth cell of a wire is lit, and with
signals 6 apart it is every third one, as each signal is doubled before a bar.

In a wire full of electrons that are 4 cells apart, each one is after 4 generations where the one before it was, and the wire looks the same. So
in every 8th or 64th generation the light seems to stand still, as the wheels of a coach in a film.
"""

from circuit import BITS, TICK

from wirematrix import Circuit
from wirematrix.library import And, Clock, FlipFlopT, SevenSegment

# The distance between two signals.
STEP = 4
# How many periods after the start the first tick comes.
LATE = 6


def counter(name: str) -> Circuit:
    """The clock and the counter at the top, and the display below them."""
    circuit = Circuit(name)
    clock = circuit.add(Clock(TICK, first=LATE * STEP, pace=STEP), at=(0, -26))
    display = circuit.add(SevenSegment, at=(0, 0))
    carry = clock.Y

    for bit in range(BITS):
        x = 57 + bit * 33
        digit = circuit.add(FlipFlopT, at=(x, -16), orientation='m270')

        carry >> digit.T
        digit.Q >> display.ports[f'B{2**bit}']

        if bit < BITS - 1:
            gate = circuit.add(And, at=(x + 10, -20), variant=2)

            carry >> gate.A
            digit.Q >> gate.B
            carry = gate.Y

        circuit.add_label(str(2**bit), digit)

    circuit.add_label('CLOCK', clock)
    return circuit


circuit = counter('SevenSegmentFor4')
