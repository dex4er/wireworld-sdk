"""The same decade counter in another way. It counts as any binary counter does, and is sent back to 0 after 9.

The one in circuit.py has its gates between the bits, so that they never come to 10. It is small, and made for the number 9 only. Here the counter is a finished part that knows
nothing about tens. It has an input R, for "reset", and two gates beside it watch the number:

    clock --+-------------------------> C +---------+
            |                             | Counter |--> Q3 Q2 Q1 Q0
            +--> and Q0 --> and Q3 --> R  +---------+    |        |
                     ^          ^                        |        |
                     |          +------------------------+        |
                     +--------------------------------------------+

               8 4 2 1
        8      1 0 0 0
        9      1 0 0 1    both gates are open, and the next tick comes to R as well
        0      0 0 0 0

Counters in real devices are often made like this. For 12 hours or 60 seconds take the same counter and watch another number.

- Two bits are enough to find the 9. Among the numbers from 0 to 9 it is the only one with both the bit of 8 and the bit of 1. The ones from 11 on have both too, but
  the counter never comes there.

- The tick after 9 comes to C and R together. R wins in the counter, so this tick does not count.

- The counter goes back with a tick, not as soon as the gates find the number. This is called a synchronous reset. Otherwise the 9 would be gone at once. There are counters that
  clear themselves at once, when they find a 10. Then the 10 is there for a short moment, and whatever looks at it in this moment sees a wrong number.

How it is built in WireWorld:

- The tick needs time for both gates, so its straight wire to C has loops. Both signals have to be in the counter in the same moment.

- Q3 goes back to the gate over the top of the counter, and Q0 below it. So no wires cross.

- The higher bits come out later, as the carry gets to them one after another. The wires of the lower ones to the display have loops, so the whole number comes to it at once.

- From a tick until the gates know the new number it takes longer than in circuit.py, but a tick has more than enough time.
"""

from wirematrix import Circuit
from wirematrix.library import And, Clock, Counter, SevenSegment

# The distance between two signals.
STEP = 6
# The time for one digit, in generations. The display looks at the number 8 times in it.
TICK = 8 * 16 * STEP
# How many periods after the start the first tick comes.
LATE = 5
# The number for each bit, from the lowest one.
WEIGHTS = (1, 2, 4, 8)


def decade(name: str) -> Circuit:
    """The clock, both gates and the counter at the top, and the display below them."""
    circuit = Circuit(name, period=STEP)
    clock = circuit.add(Clock(TICK, first=LATE * STEP, pace=STEP), at=(-34, -56), orientation='r90')
    counter = circuit.add(Counter(len(WEIGHTS)), at=(3, -58))
    odd = circuit.add(And, at=(-31, 1), orientation='r180')
    nine = circuit.add(And, at=(0, -60), orientation='m270')
    display = circuit.add(SevenSegment, at=(0, 0))

    # The tick after 9 comes to R as well.
    counter.Q3 >> nine.B
    nine.Y >> counter.R
    counter.Q0 >> odd.A
    clock.Y >> odd.B
    odd.Y >> nine.A
    clock.Y >> counter.C

    for bit, weight in enumerate(WEIGHTS):
        counter.ports[f'Q{bit}'] >> display.ports[f'B{weight}']

    circuit.add_label('CLOCK', clock)
    circuit.add_label('COUNTER', counter)
    circuit.add_label('ODD', odd)
    circuit.add_label('9', nine)
    return circuit


circuit = decade('DecadeWithReset')
