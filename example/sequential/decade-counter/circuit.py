"""A decade counter. It counts from 0 to 9, and then begins anew.

People count in tens, and circuits in twos. A row of four T flip-flops counts to 15 before it begins anew, as in the example
seven-segment. For a clock, a scale or a price on a petrol pump it has to stop at 9. So in such things there is a counter of this kind for each
digit that people see, and the number is kept as digits of 4 bits each, which is called BCD, binary-coded decimal.

Only one step is different from a plain binary counter:

               8 4 2 1
        ...
        7      0 1 1 1
        8      1 0 0 0    the carry goes through all the bits, as always
        9      1 0 0 1
        0      0 0 0 0    here it would be 1 0 1 0, a 10

After 9 the bit of 1 goes back to 0 and sends a carry. In a binary counter it would turn on the bit of 2. Here two things have to happen in place of
that: the bit of 2 stays as it is, and the bit of 8 goes off. Both depend on a single question, whether the bit of 8 is on, as it is so only
in 8 and 9, and the bit of 1 sends no carry after 8.

    clock --> bit 1 --carry--+--> "and not 8" --> bit 2 --> bit 4 --> J
                             |        |                                bit 8 --+
                             +--> "and 8" ---------------------------> K       |
                                      |                                        |
                                      +----------------------------------------+

- The bits of 1, 2 and 4 are T flip-flops. Each of them changes with a signal, and the And gates between them make the carry.

- The bit of 8 is a JK flip-flop. J turns it on, with the carry from the bit of 4 after 7, and K turns it off after 9. A T flip-flop would need both
  signals joined on a single wire. The JK has an input for each of them.

- The carry of the bit of 1 goes one of two ways. The Nimply, "carry and not 8", lets it through to the bit of 2. The And, "carry and 8", sends it
  to K. This one is also the carry of the whole digit: with it a next counter would count the tens.

How it is built in WireWorld:

- No wires cross. The bit of 8 has to come back to the gates at the left, and K is fed from there, so two wires go over the whole counter,
  one above the other. The And is a CrossAnd, which lets the bit of 8 through to the Nimply behind it, and would need a crossing otherwise.

- The bit of 8 comes back late, as the wire is long. The way around, from the gates through all the flip-flops and back, takes 276 generations. The state has to be there before
  the next tick, and a tick takes 768, so there is time enough.

- The carry on its way to J goes through the bits of 2 and 4, and the wire to K is straight. They never come after the same tick, but the flip-flop takes
  both inputs in the same moment, so the wires are made equally long.

- The display looks at the number by itself every 96 generations, and a tick is 8 times as long. The clock starts a few periods late, so that the number changes
  while the display does not look at it, or it would show a wrong digit for a while.
"""

from wirematrix import Circuit
from wirematrix.library import And, Clock, CrossAnd, FlipFlopJK, FlipFlopT, Nimply, SevenSegment

# The distance between two signals.
STEP = 6
# The time for one digit, in generations. The display looks at the number 8 times in it.
TICK = 8 * 16 * STEP
# How many periods after the start the first tick comes.
LATE = 2


def decade(name: str) -> Circuit:
    """The clock and the counter at the top, and the display below them."""
    circuit = Circuit(name)
    clock = circuit.add(Clock(TICK, first=LATE * STEP, pace=STEP), at=(-34, -22))
    one = circuit.add(FlipFlopT, at=(25, -27), orientation='m270')
    carry = circuit.add(And, at=(29, -41))
    over = circuit.add(CrossAnd, at=(46, -46), orientation='m270')
    on = circuit.add(Nimply, at=(69, -33), orientation='m90')
    two = circuit.add(FlipFlopT, at=(76, -24), orientation='m270')
    carry_2 = circuit.add(And, at=(86, -40))
    four = circuit.add(FlipFlopT, at=(100, -18), orientation='m270')
    carry_4 = circuit.add(And, at=(105, -34))
    eight = circuit.add(FlipFlopJK, at=(122, -31), orientation='m270')
    display = circuit.add(SevenSegment, at=(0, 0))

    clock.Y >> one.T
    one.Q >> display.B1
    clock.Y >> carry.A
    one.Q >> carry.B

    # After 9 the carry goes to K of the bit of 8, and otherwise on to the bit of 2.
    carry.Y >> on.A
    carry.Y >> over.B
    over.Z >> on.B

    on.Y >> two.T
    two.Q >> display.B2
    on.Y >> carry_2.A
    two.Q >> carry_2.B

    carry_2.Y >> four.T
    four.Q >> display.B4
    carry_2.Y >> carry_4.A
    four.Q >> carry_4.B

    carry_4.Y >> eight.J
    eight.Q >> display.B8
    over.Y >> eight.K
    eight.Q >> over.A

    circuit.add_label('CLOCK', clock)
    for weight, digit in ((1, one), (2, two), (4, four), (8, eight)):
        circuit.add_label(str(weight), digit)
    return circuit


circuit = decade('DecadeCounter')
