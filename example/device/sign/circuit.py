"""A sign with two words that take turns, letter by letter in a row, as above the door of a shop.

    clock --> T flip-flop --+-----------+-----------+-----------+-----------+     which word it is now
                            |           |           |           |           |
                         +-----+     +-----+     +-----+     +-----+     +-----+
                         | H W |     | E O |     | L R |     | L L |     | O D |  two shapes in each memory
                         +-----+     +-----+     +-----+     +-----+     +-----+
                         |  H  |     |  E  |     |  L  |     |  L  |     |  O  |  pixels
                         +-----+     +-----+     +-----+     +-----+     +-----+

A display for a text is a row of displays for a single character. In a real one each of them gets the number of its letter, 7 or 8 bits, so it can show
anything, but somebody has to bring all these bits. A sign that knows only two words needs a single bit for the whole row. Each display has
in its memory only the two letters that ever come to its place, and the bit chooses between them.

The flip-flop changes with each tick of the clock, so it divides by two: a tick turns the second word on, and the next one the first word
again. This is how the turn signal of a car or the light at a level crossing goes from one side to the other.

How it is built in WireWorld:

- A display has to be hardly wider than its letter, or nobody reads the row as a word. So the 15 loops of its memory, one for each
  pixel, are in pairs one below another, with the wires to the pixels at the outer sides.

- The wire from the flip-flop goes along the top of the row and has a branch for each display. With one bit nothing crosses. With two bits, for four words, one wire would
  have to cross the branches of the other.

- The bit travels one cell in a generation, so each display gets it about 160 generations after the one before. The word
  changes from the left to the right, and a tick has to be long enough for the last letter: with 8 of them it starts to change 1100 generations after
  the first one.

- Each display looks into its memory once in a round of 96 generations, and the bit comes to each of them at another moment of its round. With more bits
  some of them could be old and some new at that moment, and a wrong letter would flash. A single bit is either old or new,
  and both are right.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.font import write
from wirematrix.library import CharacterDisplay, Clock, FlipFlopT

FIRST = 'HELLO'
SECOND = 'WORLD'
LETTERS = 8
# The distance between two signals.
STEP = 6
# The time for one word, in generations. A display looks for its letter 32 times.
TICK = 32 * 16 * STEP
# From one letter to the next one, in cells. The gap between them is about one and a half pixels.
APART = 160


def sign(name: str, first: str, second: str) -> Circuit:
    """The clock and the flip-flop at the top, and a display for each letter. The shorter word ends with spaces."""
    circuit = Circuit(name)
    clock = circuit.add(Clock(TICK, first=TICK // 2, pace=STEP), at=(-80, -40))
    word = circuit.add(FlipFlopT, at=(30, -30), orientation='m270')

    clock.Y >> word.T

    length = max(len(first), len(second))
    for number, letters in enumerate(zip(first.ljust(length), second.ljust(length), strict=True)):
        display = circuit.add(CharacterDisplay(''.join(letters)), at=(number * APART, 0))

        word.Q >> display.B1

    circuit.add_label('CLOCK', clock)
    return circuit


def known(word: str) -> bool:
    """Whether there are shapes for all the letters."""
    try:
        return 1 <= len(word) <= LETTERS and '\n' not in word and bool(write(word) or word.isspace())
    except ValueError:
        return False


circuit = sign('Sign', FIRST, SECOND)

if __name__ == '__main__':
    opts = GetOpt().option('first=s', default=FIRST).option('second=s', default=SECOND).parse()
    if not opts or sys.argv[1:] or not known(opts.first) or not known(opts.second):
        raise SystemExit(f'Usage: circuit.py [--first <1 to {LETTERS} characters of ASCII>] [--second <the same>]')

    circuit = sign('Sign', opts.first, opts.second)
