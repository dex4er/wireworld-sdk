"""A counter that shows its number as a digit. It counts from 0 to F, and then begins anew.

The same is in each thing with digits that change: a clock, a petrol pump, the display of a lift. The number itself is
kept as bits, one flip-flop for each of them, and a seven-segment display makes a digit of them that people can read.

    clock --+--> bit 1 --> bit 2 --> bit 4 --> bit 8
                   |         |         |         |
                 +-----------------------------------+
                 |  decoder and seven bars of light  |
                 +-----------------------------------+

How it is built in WireWorld:

- The counter is a row of T flip-flops, and each of them changes with a signal. The bit of 1 changes with each tick of the
  clock. The next one changes only when all the bits before it are 1, which the And gates between them find out. So the
  carry goes from one bit to the next.

- The display needs all the bits of the number together. The ones of the higher bits are later, as the carry has a longer way
  to them, so the wires of the lower ones go around to be as long.

- The display looks at the number by itself, every 96 generations. A tick is 8 times as long. So the display is at
  the same point of its round each time a new number comes, and what happens with one digit happens with all of them.

- The clock starts 6 periods late. The display takes the bits one after another, which needs up to half of its round. If the
  number changed at that moment, it would take some bits of the old number and some of the new one, and show a wrong
  digit for a while. With the later start the number changes in the other half.

- A digit does not change as a whole. The bars get their signals one after another, and the light needs time to run
  through a bar. Then the digit stands still for most of the 768 generations.
"""

from wireworld import Circuit
from wireworld.library import And, FlipFlopT, Memory, SevenSegment

BITS = 4
# The distance between two signals.
STEP = 6
# The time for one digit, in generations. The display looks at the number 8 times in it.
TICK = 8 * 2**BITS * STEP
# How many periods after the start the first tick comes.
LATE = 6


def counter(name: str) -> Circuit:
    """The clock and the counter at the top, and the display below them."""
    circuit = Circuit(name)
    # A number with a single 1 gives one signal in a round.
    clock = circuit.add(Memory(1 << LATE, TICK // STEP, STEP), at=(-34, -22))
    display = circuit.add(SevenSegment, at=(0, 0))
    carry = clock.Q

    for bit in range(BITS):
        x = 30 + bit * 40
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


circuit = counter('SevenSegment')
