"""The text of circuit.py with signals 4 generations apart in place of 6, to compare them.

It shows the same letters, and they do not change any faster. The display looks for a letter every 64 generations and not every 96, but most of the time
goes to the light, which moves by one cell in a generation in both of them. The pixels are darker: here every fourth cell of a wire is lit, and with signals
6 apart it is every third one, as each signal is doubled before a pixel.

In a wire full of electrons that are 4 cells apart, each one is after 4 generations where the one before it was, and the wire looks the same. So
in every 8th or 64th generation the light seems to stand still, as the wheels of a coach in a film.
"""

import sys

from circuit import BITS, LETTERS, TEXT, TICK, known
from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import And, CharacterDisplay, Clock, FlipFlopT

# The distance between two signals.
STEP = 4
# How many periods after the start the first tick comes.
LATE = 4


def message(name: str, text: str) -> Circuit:
    """The clock and the counter at the top, and the display below them. A shorter text ends with spaces."""
    circuit = Circuit(name)
    clock = circuit.add(Clock(TICK, first=LATE * STEP, pace=STEP), at=(-29, -39))
    display = circuit.add(CharacterDisplay(text.ljust(LETTERS)), at=(0, 0))
    carry = clock.Y

    for bit in range(BITS):
        x = 28 + bit * 33
        digit = circuit.add(FlipFlopT, at=(x, -29), orientation='m270')

        carry >> digit.T
        digit.Q >> display.ports[f'B{2**bit}']

        if bit < BITS - 1:
            gate = circuit.add(And, at=(x + 10, -34), variant=2)

            carry >> gate.A
            digit.Q >> gate.B
            carry = gate.Y

        circuit.add_label(str(2**bit), digit)

    circuit.add_label('CLOCK', clock)
    return circuit


circuit = message('TextFor4', TEXT)

if __name__ == '__main__':
    opts = GetOpt().option('text=s', default=TEXT).parse()
    if not opts or sys.argv[1:] or not known(opts.text):
        raise SystemExit(f'Usage: period4.py [--text <1 to {LETTERS} characters of ASCII>]')

    circuit = message('TextFor4', opts.text)
