"""A seven-segment display with its decoder. It counts from 0 to F and shows each number as a digit.

A computer keeps a number as bits, and people want to see a digit. A display of seven bars is enough for that,
as in a calculator, a clock or a lift. Between the bits and the bars there is a decoder, which knows for each
number which bars have to be lit:

          A              A  B  C  D  E  F  G
        -----         0  #  #  #  #  #  #  .
     F |     | B      1  .  #  #  .  .  .  .
       |  G  |        2  #  #  .  #  #  .  #
        -----         3  #  #  #  #  .  .  #
     E |     | C      4  .  #  #  .  .  #  #
       |     |        ...
        -----         E  #  .  .  #  #  #  #
          D           F  #  .  .  .  #  #  #

It can be made of gates, some for each bar, and then their wires cross each other in many places. The other way is to
write the table into a memory that is only read, a ROM, and to look up the number there. Such a memory with the shapes of
letters was the character generator of old terminals. Here each bar has its own column of the table.

    clock --+--> counter
            |     | | | |
            +--> 1 2 4 8 -----> table A, flip-flop, doubler --> bar A
                 the pulse  +-> table B, flip-flop, doubler --> bar B
                 waits      +-> ...

How it is built in WireWorld:

- The table turns. A memory of wire has no addresses. The 16 bits of each column go around in a loop, one every 6
  generations, and all that one can choose is the moment to look. So the number has to be made into time: a pulse that
  comes n steps later finds the bit of the number n. The first computers with mercury tubes or magnetic drums waited for
  their data in the same way.

- From a number to time. The pulse goes through four stages, one for each bit of the counter. In each of them there are
  two ways. When the bit is 0, it takes the short one. When it is 1, it takes the long one, which has 1, 2, 4 or 8 steps
  more. For a 13, which is 8 + 4 + 1, these are 13 steps together. An AND gate opens the long way, and an XOR closes the
  short one at the same moment, as two signals there cancel each other. No wires cross in it.

- What is found has to stay. The bit is at the exit of the table for a single moment, and the light is needed until the
  next digit. A D flip-flop takes the bit when the pulse comes, and sends a signal every 6 generations as long as it keeps
  a 1.

- The light has to be bright. A signal every 6 generations leaves most of a wire dark. So behind each flip-flop there is a
  frequency doubler, and the bars are bundles of 8 wires. A third of the cells of a lit bar are heads then, and as many are
  tails, which is all that a wire can hold.

- The pulse is not everywhere at once. It goes along the seven flip-flops from the right to the left, and needs 24
  generations from one to the next. In this time the tables turn by 4 bits. So each of them starts turned by 4 bits more
  than the one before it, and the pulse finds the same digit in all of them.

- The clock is a loop of 768 generations. In one tick the tables turn exactly 8 times, so each pulse finds them in the same
  position.

- The pulse starts 18 generations after the tick, from a second exit of the same loop. The tick changes the counter, and
  the pulse has to see all the bits of the new number. If both started together, it would be at the first stage before the
  change and at the last one after it.

- A digit does not change as a whole. The pulse comes later for a larger number, and from bar to bar, so the bars change one
  after another. When all have changed, the digit stands still for more than 500 generations. Only the F is shorter, as its
  pulse waits the longest and the one of the 0 after it does not wait at all.
"""

from bar import Bar, Doubler

from wireworld import Circuit
from wireworld.circuit import Part
from wireworld.library import And, FlipFlopD, FlipFlopT, Memory, Or, Shift, Xor

# The distance between two bits that follow each other in a table, and between the electrons of a lit bar.
STEP = 6
BITS = 4
DIGITS = 2**BITS
# The time for one digit, in generations. The tables turn in it exactly 8 times.
TICK = 8 * DIGITS * STEP
# How many generations the pulse starts after the tick of the counter.
WAIT = 18

# The digits for which each bar is lit.
LIT = {
    'A': '02356789ACEF',
    'B': '01234789AD',
    'C': '013456789ABD',
    'D': '0235689BCDE',
    'E': '0268ABCDEF',
    'F': '045689ABCEF',
    'G': '2345689ABDEF',
}
# The bars from the left to the right, as their wires go down without crossing. The pulse comes from the right.
ORDER = 'DEGFABC'
# The place of each bar on the display, and how it is turned.
BARS = {
    'A': (11, 0, 'r180'),
    'B': (47, 12, 'r90'),
    'C': (47, 59, 'r90'),
    'D': (12, 94, 'r0'),
    'E': (0, 59, 'r90'),
    'F': (0, 12, 'r90'),
    'G': (12, 47, 'r0'),
}
LENGTH = 40
WIRES = 8
# The distance between two drivers, and for how many steps the pulse goes from one to the next.
DRIVER = 24
WAY = DRIVER // STEP
# The place in the table that passes the first driver when the pulse for a 0 comes.
FIRST = 8


def late(weight: int) -> Circuit:
    """The pulse P goes on to Y, and it comes so many steps later when there is a signal on B."""
    circuit = Circuit(f'Late{weight}', period=STEP)
    pulse = circuit.add_input('P', at=(-1, 14))
    bit = circuit.add_input('B', at=(5, -2), facing='N')

    # The elements.
    long = circuit.add(And, at=(0, 0), orientation='m90', variant=0)
    short = circuit.add(Xor, at=(14, 10), orientation='m180', variant=0)
    wait = circuit.add(Shift(weight, STEP), at=(20, 0), orientation='m180')
    either = circuit.add(Or, at=(28, 12))

    # The connections between them.
    pulse >> long.A
    bit >> long.B
    pulse >> short.A
    long.Y >> short.B
    long.Y >> wait.A
    wait.Y >> either.A
    short.Y >> either.B
    either.Y >> circuit.add_output('Y', at=(33, 14))
    return circuit


def driver(name: str, digits: str, turn: int) -> Circuit:
    """Its Q is on after a pulse on C when the digit that is just passing is one of these."""
    circuit = Circuit(name, period=STEP)
    pulse = circuit.add_input('C', at=(-3, -3), facing='N')
    table = sum(1 << (int(digit, DIGITS) + turn) % DIGITS for digit in digits)

    # The elements.
    column = circuit.add(Memory(table, DIGITS, STEP), at=(-6, 7), orientation='m180')
    kept = circuit.add(FlipFlopD, at=(0, 0), orientation='m270', variant=1)
    brighter = circuit.add(Doubler(), at=(7, 26), orientation='r90')

    # The connections between them.
    column.Q >> kept.D
    pulse >> kept.C
    kept.Q >> brighter.A
    brighter.Y >> circuit.add_output('Q', at=(11, 33), facing='S')
    return circuit


def display(name: str) -> Circuit:
    """A counter at the top, the decoder below it, and the digit at the bottom."""
    circuit = Circuit(name)
    clock = circuit.add(Memory(1, TICK // STEP, STEP, tap=WAIT), at=(-61, -30))
    carry = clock.Q
    pulse = clock.Tap

    # The counter, and the pulse that waits for as many steps as the number says.
    for bit in range(BITS):
        x = bit * 43
        digit = circuit.add(FlipFlopT, at=(x + 7, -25), orientation='m270', variant=1)
        stage = circuit.add(late(2**bit), at=(x, 0))

        carry >> digit.T
        digit.Q >> stage.B
        pulse >> stage.P
        pulse = stage.Y

        if bit < BITS - 1:
            gate = circuit.add(And, at=(x + 11, -33), variant=0)

            carry >> gate.A
            digit.Q >> gate.B
            carry = gate.Y

        circuit.add_label(str(2**bit), (x + 14, -10))

    # The tables with the flip-flops, from the right to the left as the pulse comes to them.
    drivers: dict[str, Part] = {}
    for number, letter in enumerate(reversed(ORDER)):
        part = driver(f'Driver{letter}', LIT[letter], FIRST + number * WAY)
        drivers[letter] = circuit.add(part, at=((len(ORDER) - 1 - number) * DRIVER - 5, 24))

        pulse >> drivers[letter].C

    # What shows it.
    for letter in 'FGEDABC':
        x, y, turned = BARS[letter]
        bar = circuit.add(Bar(LENGTH, WIRES), at=(x + 56, y + 62), orientation=turned)

        drivers[letter].Q >> bar.A

        circuit.add_label(letter, drivers[letter].Q)

    circuit.add_label('CLOCK', (-52, 6))
    return circuit


circuit = display('SevenSegment')
