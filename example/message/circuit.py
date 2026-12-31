"""A display that spells a word, one letter after another. The word is in a memory.

A seven-segment display knows the letters from A to F, so with a 0 in the place of an O there are words for it: CAFE, FACADE,
C0FFEE. Programmers have used them for a long time. DEADC0DE marks memory that nobody should read any more, and it is
easy to notice among other numbers.

    clock --> bit 1 --> bit 2 --> bit 4      the counter: which letter it is now
                |         |         |
              +-----------------------+
              |  memory with 8 words  |      the letter with this number, as 4 bits
              +-----------------------+
                 |     |     |     |
              +-----------------------+
              |  decoder and display  |      the bars that make it
              +-----------------------+

This is how each device shows a text that never changes, from "HELLO" on a till to the menu of a coffee machine. The counter does not
know what it counts, and the memory does not know when it is asked. A processor begins in the same way: a counter gives the
address, and the memory answers with the next instruction. Here it is only a letter.

How it is built in WireWorld:

- Two memories work one after another. The decoder in the display is one too, with the bars of each digit in place of the
  letters. In both of them the words go around in loops, 16 places long, and are looked up once in a round, every 96 generations.

- A number that changes just when a memory looks for it is taken in parts, some bits of the old one and some of the new one, and a
  wrong letter flashes. The clock starts 6 periods late, so the counter changes while the first memory is only waiting. The second one
  gets its letters from the first one, always at the same point of the round, and the wires between them make it a safe one.

- A tick is 8 rounds long, as people need more time than the memory. A letter stands still for most of the 768 generations.

- A number is written with its highest bit at the left, but the display has the lowest one there. The memory is therefore turned
  over, or the four wires between them would have to cross. The counter above it is turned over as well, and it counts from the
  right to the left, as we write.
"""

import re
import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit
from wireworld.library import And, FlipFlopT, Memory, Rom, SevenSegment

TEXT = 'DEADC0DE'
# The counter has 3 bits, so there are 8 letters.
BITS = 3
LETTERS = 2**BITS
# The distance between two signals.
STEP = 6
# The time for one letter, in generations. Both memories look for theirs 8 times in it.
TICK = 8 * 16 * STEP
# How many periods after the start the first tick comes.
LATE = 6


def message(name: str, text: str) -> Circuit:
    """The clock and the counter at the top, the memory below them, and the display at the bottom."""
    circuit = Circuit(name)
    # The last letter of a shorter word stays until the end.
    letters = [int(letter, 16) for letter in text.ljust(LETTERS, text[-1])]
    # A number with a single 1 gives one signal in a round.
    clock = circuit.add(Memory(1 << LATE, TICK // STEP, STEP), at=(131, -32), orientation='m0')
    memory = circuit.add(Rom(letters, bits=4), at=(18, 0), orientation='m0')
    display = circuit.add(SevenSegment, at=(0, 107))
    carry = clock.Q

    for bit in range(BITS):
        x = 120 - bit * 40
        digit = circuit.add(FlipFlopT, at=(x, -21), orientation='r90')

        carry >> digit.T
        digit.Q >> memory.ports[f'A{bit}']

        if bit < BITS - 1:
            gate = circuit.add(And, at=(x - 6, -29), orientation='m0')

            carry >> gate.A
            digit.Q >> gate.B
            carry = gate.Y

        circuit.add_label(str(2**bit), digit)

    for bit in range(4):
        memory.ports[f'Q{bit}'] >> display.ports[f'B{2**bit}']

    circuit.add_label('CLOCK', clock)
    circuit.add_label('ROM', (100, 97), of=memory)
    return circuit


circuit = message('Message', TEXT)

if __name__ == '__main__':
    opts = GetOpt().option('text=s', default=TEXT).parse()
    if not opts or sys.argv[1:] or not re.fullmatch(f'[0-9A-Fa-f]{{1,{LETTERS}}}', opts.text):
        raise SystemExit(f'Usage: circuit.py [--text <1 to {LETTERS} digits from 0 to F>]')

    circuit = message('Message', opts.text)
