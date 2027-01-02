"""The digital clock with seconds: six displays, and two colons that blink once in a second.

It is the clock of circuit.py with one more pair of counters. The beat comes each half a second, and the same flip-flop as there makes whole
seconds of it and lights the colons. 60 seconds and 60 minutes are the same thing for a counter, so both pairs are the same.

    beat --> : 2 --> seconds --> minutes --> hours
              |      0 - 59      0 - 59      0 - 23
              |        |            |          |
              |      waits        waits        |
            waits      |            |          |
            colons  displays     displays   displays

What is new is the time. In a ripple counter the change runs from one digit to the next one, and it needs about 2000 generations from the seconds
to the hours. That is longer than a second here. A clock without seconds may show 23:00 for a moment, but this one would show 23:59:00 for a
half of a second, and then 23:00:00 for the other half.

So each digit waits for the slowest one. The bits of the seconds go through long delays before they come to their display, the ones of the minutes
through shorter ones, and the hours do not wait at all. All of it then comes at once. What the displays show is a bit older than what is in
the counters, but nobody can tell. Computers do the same where parts of one number are ready at different times: the early ones are kept until the last
one is there.

How it is built in WireWorld:

- A delay is a folded wire. Each bit has its own, as narrow as the distance between two bits, so they stand side by side under the counters. A
  third of all the cells is there. When the time changes one can see it coming down through them.

- The displays look at their numbers all at the same time, every 96 generations. A digit changes in the first such moment after its bits have
  come. So it is enough when all of them come between the same two looks, and they come in the middle, as far from both as possible.

- The colons wait too. They are lit in the first half of each second that one sees, and not of the one that is in the counters already. Both
  have the same signal, but the left one has to cross the carry to the hours, which comes later, so the right one gets a longer delay.

- The light of the left colon goes over the counters of the minutes. So each colon needs only one crossing, as in the clock without
  seconds.
"""

from chain import add_crossing, add_sixty
from counters import BITS, STEP, hours
from face import above, add_colon, add_digit, digit, later
from setting import asked, read

from wirematrix import Circuit
from wirematrix.library import And, Clock, FlipFlopT

# The time at the start, for the circuit below.
TIME = '21:37:00'
# Half a second, in generations. A whole one is 20 times as long as the round in which a display looks at its number.
HALF = 960
# How many periods after the start the first beat comes. It sets the point of that round in which the numbers change.
LATE = 147
# Where the displays are, from the tens of the hours to the seconds.
PLACES = (0, 192, 432, 624, 864, 1056)
DISPLAY = 200
# How many generations the bits of each digit wait for the hours.
WAIT = (0, 0, 828, 1236, 1746, 2154)
# The same for both colons, so that they light up when the digits change.
GLOW = (610, 1206)


def seconds_clock(name: str, hour: int, minute: int, second: int) -> Circuit:
    """The beat and the counters at the top, the delays below them, and the displays at the bottom."""
    circuit = Circuit(name)
    beat = circuit.add(Clock(HALF, first=LATE * STEP, pace=STEP), at=(800, -250))
    half = circuit.add(FlipFlopT, at=(852, -185))
    full = circuit.add(And, at=(867, -195))
    seconds = add_sixty(circuit, PLACES[4], second)
    minutes = add_sixty(circuit, PLACES[2], minute)
    inside = hours(hour)
    day = circuit.add(inside, at=above(PLACES[0], inside, 'A1'))

    # The flip-flop still shows its old state when the beat comes. So every second beat goes through, the one that turns it off.
    beat.Y >> half.T
    beat.Y >> full.A
    half.Q >> full.B
    full.Y >> seconds.units.T
    carry, right = add_crossing(circuit, PLACES[4], seconds.tens.C, half.Q, 9)
    carry >> minutes.units.T
    carry, left = add_crossing(circuit, PLACES[2], minutes.tens.C, half.Q, 6)
    carry >> day.T

    digits = digit(day, 'A', (1, 2)), digit(day, 'B', tuple(BITS)), *minutes.digits, *seconds.digits
    for place, wait, bits in zip(PLACES, WAIT, digits, strict=True):
        waited = {weight: later(circuit, bit, wait, (place + BITS[weight], 40)) for weight, bit in bits.items()}
        add_digit(circuit, (place, DISPLAY), waited)
    for x, light, wait in ((384, left, GLOW[0]), (816, right, GLOW[1])):
        add_colon(circuit, (x + 16, DISPLAY + 110), later(circuit, light, wait, (x, -70)))

    circuit.add_label('CLOCK', beat)
    circuit.add_label('HOURS', day)
    circuit.add_label('TENS', minutes.tens)
    circuit.add_label('MINUTES', minutes.units)
    circuit.add_label('TENS', seconds.tens)
    circuit.add_label('SECONDS', seconds.units)
    return circuit


circuit = seconds_clock('SecondsClock', *(read(TIME, seconds=True) or (0, 0, 0)))

if __name__ == '__main__':
    circuit = seconds_clock('SecondsClock', *asked(seconds=True))
