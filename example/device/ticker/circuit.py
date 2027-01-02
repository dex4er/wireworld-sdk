"""A text that runs along a row of displays, as the news on the front of a building.

              +-----+     +-----+     +-----+     +-----+     +-----+     +-----+     +--------+
        <-----|     |<----|     |<----|     |<----|     |<----|     |<----|     |<----|  TEXT  |    one signal for each letter
              |  H  |     |  E  |     |  L  |     |  L  |     |  O  |     |     |     +--------+
              +-----+     +-----+     +-----+     +-----+     +-----+     +-----+

The text comes in at the right end. With each tick every display takes over the letter of its neighbour at the right, so the whole text moves
by one place to the left. This is a shift register, only with letters in place of bits. A sign of any width needs only one input, and it can
show a text that is much longer than itself.

With numbers of 4 bits for the letters, each display would have 4 flip-flops, and the wires of the bits would cross the one of
the clock. Here one wire is enough for all, as a letter is not a number but a moment. Time is divided in rounds of 96 generations, and each round in 16
places, one for each letter that the displays know. A signal in the place 0 is the first of these letters, in the place 1 the
second one, and so on.

How it is built in WireWorld:

- In each display the shapes of the letters go around in 15 loops, one for each pixel, and a round takes 96 generations as well. So when the
  signal comes, its letter is just passing in all of the loops, and flip-flops keep what is there.

- The text is a long loop at the right, with one electron for each letter. A letter has 768 generations, which are 8 rounds, and the
  electron is in the first one, in the place of its letter.

- The way through a display is a folded wire, and a signal needs exactly one tick for it. This is all that makes the text move: there is no
  clock. The displays touch each other, as a wire between them would make the way longer, and a signal that is 6 generations late is another letter.

- The way from the text to the first display is 96 generations, a whole round, for the same reason.
"""

import sys
from itertools import pairwise

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Endpoint
from wirematrix.font import write
from wirematrix.library import BitSequence, TickerDisplay

TEXT = 'HELLO WIREWORLD'
DISPLAYS = 6
# How many letters go around, and how many different ones there can be.
LETTERS = 16
PLACES = 16
# The distance between two signals.
STEP = 6
ROUND = PLACES * STEP
# The time for one letter, in generations.
TICK = 8 * ROUND
# From one display to the next one, in cells.
APART = 160


def alphabet(text: str) -> str:
    """The letters that the displays have to know, with the space that is behind the text."""
    return ''.join(sorted({*text, ' '}))


def row(circuit: Circuit, letters: str) -> tuple[Endpoint, Endpoint]:
    """The displays from the right to the left. The text comes in at the first end that is returned, and leaves at the other one."""
    displays = [circuit.add(TickerDisplay(letters, TICK), at=(place * APART, 0)) for place in reversed(range(DISPLAYS))]

    for display, following in pairwise(displays):
        display.Y >> following.A
    return displays[0].A, displays[-1].Y


def ticker(name: str, text: str) -> Circuit:
    """The displays, and the text at the right of them. A shorter one ends with spaces."""
    circuit = Circuit(name)
    letters = alphabet(text)
    periods = TICK // STEP
    signals = [1 << letters.index(letter) for letter in text.ljust(LETTERS)]
    source = circuit.add(
        BitSequence(signals, LETTERS * periods, STEP, width=periods),
        at=(DISPLAYS * APART + ROUND - 64, 35),
        orientation='r180',
    )
    right, _ = row(circuit, letters)

    source.Q >> right

    circuit.add_label('TEXT', source)
    return circuit


def known(text: str) -> bool:
    """Whether there are shapes for all the letters, and places for all the different ones."""
    try:
        shapes = write(text)
    except ValueError:
        return False
    return 1 <= len(text) <= LETTERS and '\n' not in text and bool(shapes) and len(alphabet(text)) <= PLACES


circuit = ticker('Ticker', TEXT)

if __name__ == '__main__':
    opts = GetOpt().option('text=s', default=TEXT).parse()
    if not opts or sys.argv[1:] or not known(opts.text):
        raise SystemExit(
            f'Usage: circuit.py [--text <1 to {LETTERS} characters of ASCII, at most {PLACES - 1} different ones>]'
        )

    circuit = ticker('Ticker', opts.text)
