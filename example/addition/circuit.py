"""Adds two digits and shows all of it: both numbers and the sum. Then come the next two, 11 sums in a circle.

It looks like a pocket calculator. Inside, numbers go from place to place bit by bit on a single wire, as a single adder is
then enough for numbers of any length. People want to see whole digits, which stand still. Between these two worlds there
is a register with a serial input and parallel outputs: it collects the bits that come one after another, and when the number is
complete, it gives all of them at once and keeps them until the next one.

    A ------+------------------------------+
            |                              +--> adder --+
    B ------|---------------+--------------+            |
            |               |                           |
    clock --|--+------------|--+------------------------|--+
            |  |            |  |                        |  |
          register        register                    register
          8 4 2 1         8 4 2 1                     8 4 2 1
          display         display                     display

All the three registers get the same signal to take what they have. It is the latch of a display driver, and the three wires
of such a chip are here too: the data, the signal to take them, and the time itself in place of the clock for each bit.

How it is built in WireWorld:

- The numbers are in two loops of wire, one for A and one for B, with a bit every 6 generations. Each number has 8 places. Four are for
  its bits, the lowest one first, and four are empty. So the last carry has left the adder before the next
  numbers come. The clock comes just behind the four bits, as a register takes the last ones that it has got.

- The loops are like a film, and the clock is like a stroboscope. A digit needs hundreds of generations until the light has filled its
  bars, and in this time all the numbers pass. A loop with each number as long as that would have thousands of cells. But only
  the moment when the registers take a number counts. A tick is as long as 34 numbers, and the loops have 11. So in each tick
  they make three rounds and one number more, and the registers see the numbers one after another, as if they came so slowly.

- The registers do not wait for each other. Everything goes from the left to the right, and so does the signal of the clock, just beside
  the data. The displays are 192 generations apart, and the clock comes to each next one later by as much. So a
  digit on the right changes later than the one on the left, but each register gets its signal in the moment when its own number is there.

- The adder needs time too, and the sum is later by that. So the wire of the clock has a small loop before the third register, or the
  signal would come too early and take the bits of the wrong places.

- Each display looks at its number by itself, every 96 generations. A number that changes just then would make a wrong digit flash. A tick
  is 17 times as long, so what is right once is right for ever. And the displays are twice as far from each other, so the second one is at
  the same point of its round as the first one, and the third one is late only by the small loop.

- Three wires have to cross the one of the clock, which goes below all of them. So there are three crossings.

- The plus and the equals sign have nothing to do with the rest. They are bars of light with clocks of their own, in signs.py, in
  the free places between the wires of the displays.
"""

import re
import sys

from Pyjo.GetOpt import GetOpt
from signs import Equals, Plus

from wireworld import Circuit
from wireworld.library import Clock, Cross, Deserializer, Memory, SerialAdder, SevenSegment

# What is added, one after another.
SUMS = '1+2 5+4 3+3 0+1 2+6 4+3 1+1 7+2 4+1 0+0 2+2'
# How many sums the loops hold, and how many places a number has there.
COUNT = 11
PLACES = 8
BITS = 4
# The distance between two bits, in generations.
STEP = 6
# How many periods after the start the first tick comes: all the bits of the first number have passed then.
LATE = BITS
# The time for one sum. In it the loops make three rounds and one number more.
TICK = (3 * COUNT + 1) * PLACES * STEP
# From one display to the next one. It is twice the time of a round in which the display looks at its number.
APART = 192


def film(numbers: list[int]) -> Memory:
    """A loop with the numbers one after another."""
    bits = sum(number << place * PLACES for place, number in enumerate(numbers))
    return Memory(bits, COUNT * PLACES, STEP)


def addition(name: str, sums: list[tuple[int, int]]) -> Circuit:
    """The numbers, the clock and the adder at the top, then the registers, and the displays at the bottom."""
    circuit = Circuit(name)
    a = circuit.add(film([one for one, _ in sums]), at=(-42, -154), orientation='r270')
    b = circuit.add(film([two for _, two in sums]), at=(150, -127), orientation='r270')
    clock = circuit.add(Clock(TICK, first=LATE * STEP, pace=STEP), at=(-46, -113))
    adder = circuit.add(SerialAdder, at=(440, -144))

    a.Q >> adder.A
    b.Q >> adder.B

    take = clock.Y
    for place, number in enumerate((a.Q, b.Q, adder.S)):
        x = place * APART
        cross = circuit.add(Cross, at=(x + 110, -92))
        register = circuit.add(Deserializer(BITS), at=(x + 40, -62), orientation='m0')
        display = circuit.add(SevenSegment, at=(x, 0))

        number >> cross.A
        take >> cross.B
        cross.Y >> register.D
        cross.Z >> register.C
        take = cross.Z
        for bit in range(BITS):
            register.ports[f'Q{bit}'] >> display.ports[f'B{2**bit}']

    # The sum goes on, bit by bit, to whoever wants to calculate with it.
    end = circuit.add_output('S', at=(590, -139))
    adder.S >> end

    # Between the digits.
    circuit.add(Plus, at=(152, 134))
    circuit.add(Equals, at=(APART + 155, 157))

    circuit.add_label('A', (-22, -121), of=a)
    circuit.add_label('B', (170, -94), of=b)
    circuit.add_label('CLOCK', clock)
    circuit.add_label('+', adder)
    circuit.add_label('S', end)
    return circuit


def read(text: str) -> list[tuple[int, int]] | None:
    """The pairs of numbers, filled up with zeros, or nothing when they are wrong or their sum needs more than one digit."""
    sums: list[tuple[int, int]] = []
    for pair in text.split():
        found = re.fullmatch(r'([0-9A-F])\+([0-9A-F])', pair.upper())
        if not found:
            return None
        sums.append((int(found[1], 16), int(found[2], 16)))
    if not sums or len(sums) > COUNT or any(one + two >= 2**BITS for one, two in sums):
        return None
    return sums + [(0, 0)] * (COUNT - len(sums))


def results(circuit: Circuit) -> list[int]:
    """The sums that leave the adder, in one round of the loops."""
    delay = circuit.element.variants[0].delay['S']
    simulation = circuit.simulate()
    simulation.run(COUNT * PLACES * STEP + delay)
    fired = set(simulation.history['S'])
    return [
        sum(1 << bit for bit in range(PLACES) if (place * PLACES + bit) * STEP + delay in fired)
        for place in range(COUNT)
    ]


circuit = addition('Addition', read(SUMS) or [])

if __name__ == '__main__':
    opts = GetOpt().option('sums=s', default=SUMS).parse()
    sums = read(opts.sums) if opts and not sys.argv[1:] else None
    if not sums:
        raise SystemExit("Usage: circuit.py [--sums '<up to 11 sums of hexadecimal digits, as 1+2, none above F>']")

    circuit = addition('Addition', sums)
    for (one, two), result in zip(sums, results(circuit), strict=True):
        print(f'{one:X} + {two:X} = {result:X}')
