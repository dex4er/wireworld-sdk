"""A display of 3 x 5 pixels that shows a text, one letter after another.

A seven-segment display is made for digits. There is no way to show a W with it, or an R that does not look like an A. With pixels any sign
is possible, and 15 of them are enough for letters that can be read.

    clock --+--> bit 1 --> bit 2 --> bit 4 --> bit 8      the counter: which letter it is now
                   |         |         |         |
                 +-----------------------------------+
                 |  memory with a shape per letter   |    15 bits for each of them
                 +-----------------------------------+
                   |  |  |  |  |  |  |  |  |  |  |
                 +-----------------------------------+
                 |             pixels                |
                 +-----------------------------------+

The moving text above the door of a bus works like this, and so did the screens of the first home computers, only with more
pixels. There the memory with the shapes, the character generator, has each letter once, and another memory tells which letters come one
after another. Here the text is short, so the letters are in the memory in the order in which they are shown, and the number of the
counter is the number of the letter.

How it is built in WireWorld:

- The counter is a row of T flip-flops with And gates between them for the carry. The first one changes with each tick of the clock,
  and each other one when all the bits before it are 1. After 16 letters it is at 0 again, and the text begins anew.

- The shapes go around in loops of wire, one loop for each pixel. A loop has 16 places, one for each letter, with an electron where the
  pixel is lit. The display looks at them by itself, once in a round of 96 generations.

- The letter must not change while the display looks for it, or it would take some bits of the old number and some of the new
  one, and a wrong letter would flash. A tick is exactly 16 rounds, and the clock starts 14 periods late, so the number always
  changes in the safe half of a round.

- A lit pixel is a wire full of electrons, folded into a square. It takes about 260 generations until the light has filled it, and as long
  until it is gone. And the 15 loops are looked up one after another, which takes more than 300. That is why a tick has 1536 generations: a letter has to stand still for a while after that.

- No wires cross on the way to the pixels. The ones for the pixels in the middle go through the gaps between the others, and the loops
  of the memory are in the order in which the wires arrive.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit
from wireworld.font import write
from wireworld.library import And, CharacterDisplay, FlipFlopT, Memory

TEXT = 'HELLO WIREWORLD'
BITS = 4
LETTERS = 2**BITS
# The distance between two signals.
STEP = 6
# The time for one letter, in generations. The display looks for it 16 times.
TICK = 16 * 16 * STEP
# How many periods after the start the first tick comes.
LATE = 14


def message(name: str, text: str) -> Circuit:
    """The clock and the counter at the top, and the display below them. A shorter text ends with spaces."""
    circuit = Circuit(name)
    # A number with a single 1 gives one signal in a round.
    clock = circuit.add(Memory(1 << LATE, TICK // STEP, STEP), at=(145, -22))
    display = circuit.add(CharacterDisplay(text.ljust(LETTERS)), at=(0, 0))
    carry = clock.Q

    for bit in range(BITS):
        x = 209 + bit * 40
        digit = circuit.add(FlipFlopT, at=(x, -23), orientation='m270')

        carry >> digit.T
        digit.Q >> display.ports[f'B{2**bit}']

        if bit < BITS - 1:
            gate = circuit.add(And, at=(x + 4, -34))

            carry >> gate.A
            digit.Q >> gate.B
            carry = gate.Y

        circuit.add_label(str(2**bit), digit)

    circuit.add_label('CLOCK', clock)
    return circuit


def known(text: str) -> bool:
    """Whether there are shapes for all the letters."""
    try:
        return 1 <= len(text) <= LETTERS and '\n' not in text and bool(write(text) or text.isspace())
    except ValueError:
        return False


circuit = message('Text', TEXT)

if __name__ == '__main__':
    opts = GetOpt().option('text=s', default=TEXT).parse()
    if not opts or sys.argv[1:] or not known(opts.text):
        raise SystemExit(f'Usage: circuit.py [--text <1 to {LETTERS} characters of ASCII>]')

    circuit = message('Text', opts.text)
