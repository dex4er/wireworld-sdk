"""A digital clock: hours and minutes on four displays, with a colon that blinks.

It has the three parts of each such clock. Something gives a steady beat, counters divide it, and displays show what the counters
have. A quartz watch has a crystal that swings 32768 times in a second, and 15 flip-flops in a row, each of which lets every second
signal through, make one signal per second of it. Here the beat comes every half a minute, so one flip-flop is enough:

    beat --> : 2 --> units of --> tens of --> hours --> back to 0
              |      minutes      minutes     0 - 23
              |       0 - 9        0 - 5      2 digits
            colon       |            |         |   |
                     display      display   display display

The flip-flop that divides by two is on for one half of each minute and off for the other one. So it lights the colon as well.

Each counter goes on with the signal that the one before it gives at the end of its round. Most minutes only the last digit changes. At
23:59 the signal goes through all of them, and it is 00:00. It is called a ripple counter, as the change runs through it like a wave.

To set a clock means to put a number into its counters. Real ones have buttons for that, which send more signals to them. Here the
flip-flops that have to be on get their electrons before the start.

How it is built in WireWorld:

- The digits are read from the left to the right, but the carry goes from the smallest to the largest one. So everything in the counters
  runs to the left: the signal comes in at the right, and the carry leaves at the left. The beat is in the middle and has to go all the way to the
  right first.

- The colon is between the hours and the minutes, so its wire has to cross the carry to the hours. This is the only crossing outside of the
  counters.

- Each display looks at its number by itself, every 96 generations. A number that changes just then would make a wrong digit flash. A
  minute is 42 times as long, so what is right once is right for ever. But the signal comes to each counter at another
  point of this round. Two delays on the way of the carry bring all of them to the same one, where no display is looking.

- The wave needs time. The signal needs about 800 generations more to the hours than to the last digit, and the light fills the bars in
  some hundreds more. So at midnight one can see 23:00 for a while, and this is why a minute is so long. With a shorter one the
  hours would change only when the next minute has begun already.

- A digit that never goes above 2 or 5 needs only two or three bits. The other inputs of its display have no wire, and a wire without signals is a
  0. In electronics such an input must not be left open, as it would catch noise. It is connected to the ground.
"""

import re
import sys

from counters import BITS, STEP, hours, tens, units
from Pyjo.GetOpt import GetOpt

from wireworld import Circuit, Endpoint
from wireworld.library import Clock, Cross, Delay, Doubler, FlipFlopT, Nimply, Pixel, SevenSegment

# The time at the start.
TIME = '21:37'
# Half a minute, in generations. The displays look at their numbers every 96 generations, and a whole minute is 42 times as long.
HALF = 2016
# How many periods after the start the first beat comes. It sets the point of the round of 96 in which the numbers change.
LATE = 326
# Where the displays are, from the tens of the hours to the minutes. There is more room in the middle, for the colon.
PLACES = (0, 192, 432, 624)
DISPLAY = 50


def above(place: int, counter: Circuit, output: str) -> tuple[int, int]:
    """Where a counter has this output right above the first input of the display at this place."""
    x, y = counter.element.variants[0].outputs[output].at
    return place + BITS[1] - x, -y


def digital_clock(name: str, hour: int, minute: int) -> Circuit:
    """The beat and the counters at the top, and the displays below them."""
    circuit = Circuit(name)
    beat = circuit.add(Clock(HALF, first=LATE * STEP, pace=STEP), at=(348, -249))
    half = circuit.add(FlipFlopT(on=True), at=(420, -185))
    full = circuit.add(Nimply, at=(435, -195))
    inside = units(minute % 10), tens(minute // 10), hours(hour)
    ones, decades, day = (
        circuit.add(counter, at=above(place, counter, output))
        for counter, output, place in zip(inside, ('B1', 'B1', 'A1'), (PLACES[3], PLACES[2], PLACES[0]), strict=True)
    )
    to_decades = circuit.add(Delay(9 * STEP), at=(550, -178), orientation='r180')
    to_day = circuit.add(Delay(6 * STEP), at=(439, -136), orientation='r180')
    cross = circuit.add(Cross, at=(410, -160), orientation='m0')

    # The flip-flop still shows its old state when the beat comes. So every second beat goes through, the one that turns it on.
    beat.Y >> half.T
    beat.Y >> full.A
    half.Q >> full.B
    full.Y >> ones.T
    ones.C >> to_decades.A
    to_decades.Y >> decades.T
    half.Q >> cross.A
    decades.C >> to_day.A
    to_day.Y >> cross.B
    cross.Z >> day.T

    bits: list[dict[int, Endpoint]] = [
        {1: day.A1, 2: day.A2},
        {weight: day.ports[f'B{weight}'] for weight in BITS},
        {weight: decades.ports[f'B{weight}'] for weight in (1, 2, 4)},
        {weight: ones.ports[f'B{weight}'] for weight in BITS},
    ]
    for place, digit in zip(PLACES, bits, strict=True):
        display = circuit.add(SevenSegment, at=(place, DISPLAY))
        for weight, bit in digit.items():
            bit >> display.ports[f'B{weight}']
        for weight in BITS.keys() - digit.keys():
            circuit.ground(display.ports[f'B{weight}'])

    # The colon. It gets twice as many signals as there are in the wire, as the bars of the digits do, so it is as bright as they are.
    brighter = circuit.add(Doubler, at=(400, DISPLAY + 110), orientation='r90')
    dots = [circuit.add(Pixel(4), at=(408, DISPLAY + y)) for y in (135, 185)]
    cross.Y >> brighter.A
    for dot in dots:
        brighter.Y >> dot.A

    circuit.add_label('CLOCK', beat)
    circuit.add_label('HOURS', day)
    circuit.add_label('TENS', decades)
    circuit.add_label('UNITS', ones)
    return circuit


def read(text: str) -> tuple[int, int] | None:
    """The hour and the minute, or nothing when there is no such time."""
    found = re.fullmatch(r'(\d\d?):(\d\d)', text)
    if not found or int(found[1]) > 23 or int(found[2]) > 59:
        return None
    return int(found[1]), int(found[2])


circuit = digital_clock('DigitalClock', *(read(TIME) or (0, 0)))

if __name__ == '__main__':
    opts = GetOpt().option('time=s', default=TIME).parse()
    time = read(opts.time) if opts and not sys.argv[1:] else None
    if not time:
        raise SystemExit('Usage: circuit.py [--time <from 0:00 to 23:59>]')

    circuit = digital_clock('DigitalClock', *time)
