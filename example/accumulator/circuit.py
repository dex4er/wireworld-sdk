"""An accumulator. It keeps a number, adds another one to it, and keeps the sum in its place, again and again.

An adder alone gives a result and forgets it. A computer adds up a whole column of numbers, so it needs a place where the
result so far is kept, and where the next one is put. This place is the accumulator. Many of the first computers had only
this one register: a program loaded a number into it, added others, and stored it away.

    +---------------------------------+
    |                                 |
    +--> result --+                   |
                  +--> adder ---------+
         step ----+

Here nobody gives it other numbers, so it adds the same one each time and counts by 3. It has 4 bits, and what does not
fit is lost, as in every computer:

    0  3  6  9  12  15  2  5  8  11  14  1  4  7  10  13  0

15 and 3 are 18, which needs a fifth bit, and 18 without it is 2. After 16 rounds all the numbers have been there once,
as 3 and 16 have no common divisor, and it begins anew.

The bits come one after another, the lowest one first, every 6 generations. All three numbers go around in loops of wire
with 16 places, as the registers of the Wireworld computer by David Moore and Mark Owen, and each 1 is an electron.

How it is built in WireWorld:

- The place of a bit. In a loop nothing stands still. What comes out of the adder is written where the loop is at that
  moment, not where the bit was read. So the way of a bit has to take exactly one round, which is 96 generations. The way
  through the adder and its wires is 60 long, and the loop does the rest: the result leaves it from a tap, 36 generations
  after the bits have been at its end. This is how the accumulators of the machines with mercury tubes worked, too: the
  adder was a part of the round.

- The length of the loops. This way through the adder decides about it. A loop for 4 bits would be only 24 generations long,
  and a sum would come back after more than two rounds. With 16 places there is enough time, and place for larger numbers.

- When to write. The 12 places above the number have to stay empty. After 15 + 3 the carry comes into the first of them, and
  if it got into the result, it would be added again. The loop at the right gives the signal to write. It has ones at the
  four places of the number only.

- The way of this signal. The sum comes late, so the signal to write it has to be late as well. This is what the folds in its
  wire are for.

- The start. It counts from 0, so the result is an empty loop.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit
from wireworld.library import BitSequence, Memory, SerialAdder

# What is added in each round.
STEP = 3
# How many bits the numbers have. There is place for up to 15, and one more for the last carry.
BITS = 4
PLACES = 16
# The time from one bit to the next one, in generations.
BIT = 6
ROUND = PLACES * BIT


def accumulator(name: str, number: int, bits: int = BITS) -> Circuit:
    """The result, which comes out on Q bit by bit, and what adds the number to it."""
    circuit = Circuit(name)

    # The elements. The result is mirrored, so that its gates are at the side where the sum comes out.
    result = circuit.add(Memory(0, PLACES, BIT, tap=36, write=True), at=(0, 0), orientation='m0')
    step = circuit.add(BitSequence(number % 2**bits, PLACES, BIT), at=(-18, -3), orientation='r90')
    write = circuit.add(BitSequence(2**bits - 1, PLACES, BIT), at=(35, -18), orientation='m270')
    adder = circuit.add(SerialAdder, at=(3, -18), variant=1)

    # The connections between them.
    step.Q >> adder.A
    result.Tap >> adder.B
    adder.S >> result.D
    write.Q >> result.W

    # What shows it.
    end = circuit.add_output('Q', at=(23, 21), facing='S')
    result.Q >> end

    circuit.add_label('RESULT', (-3, 16), of=result)
    added = f'{number:+}'
    circuit.add_label(added, (-6 - 4 * len(added), -12), of=step)
    circuit.add_label('WRITE', (32, 16), of=write)
    circuit.add_label('Q', end)
    return circuit


def results(circuit: Circuit, count: int) -> list[int]:
    """The number that is in the accumulator in each round."""
    delay = circuit.element.variants[0].delay['Q']
    simulation = circuit.simulate()
    simulation.run(count * ROUND + delay)
    lit = set(simulation.history['Q'])
    return [
        sum(1 << bit for bit in range(PLACES) if number * ROUND + bit * BIT + delay in lit) for number in range(count)
    ]


circuit = accumulator('Accumulator', STEP)

if __name__ == '__main__':
    opts = GetOpt().option('step=i', default=STEP).option('bits=i', default=BITS).parse()
    if not opts or sys.argv[1:] or not 1 <= opts.bits < PLACES:
        raise SystemExit(f'Usage: circuit.py [--step <number>] [--bits <1 to {PLACES - 1}>]')

    circuit = accumulator('Accumulator', opts.step, opts.bits)
    print(' '.join(map(str, results(circuit, min(2**opts.bits, 16) + 1))))
