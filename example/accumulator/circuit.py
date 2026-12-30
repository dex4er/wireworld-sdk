"""An accumulator. It keeps a number, adds another one to it, and keeps the sum in its place, again and again.

An adder alone gives a result and forgets it. A computer adds up a whole column of numbers, so it needs a place where the
result so far is kept, and where the next one is put. This place is the accumulator. Many of the first computers had only
this one register: a program loaded a number into it, added others, and stored it away.

    +---------------------------------+
    |                                 |
    +--> result --+                   |
                  +--> adder ---------+
         step ----+      ^
                         |
                       carry

Here nobody gives it other numbers, so it adds the same one each time and counts by 3. It has 4 bits, and what does not
fit is lost, as in every computer:

    0  3  6  9  12  15  2  5  8  11  14  1  4  7  10  13  0

15 and 3 are 18, which needs a fifth bit, and 18 without it is 2. After 16 rounds all the numbers have been there once,
as 3 and 16 have no common divisor, and it begins anew.

The bits come one after another, the lowest one first. The adder in the middle is the one of example/serial-adder, and
all three numbers go around in loops of wire. In each of them every bit has two rows of its own, with an electron for a
1. So the result can be read there, from the lowest bit in the first rows at the top to the highest one below.

How it is built in WireWorld:

- The place of a bit. In a loop nothing stands still. What comes out of the adder is written where the loop is at that
  moment, not where the bit was read. So the way of a bit has to take exactly one round, which is 5 bits of 108
  generations each, 540 in all. The way through the adder and its wires is 241 long, and the loop does the rest: the
  result leaves it from a tap in the middle, 299 generations after the bits have been at its end. This is how the
  accumulators of the machines with mercury tubes worked, too: the adder was a part of the round.

- The start. It counts from 0, so the result is an empty loop. The first sum comes to it after 216 generations, and this is
  when the lowest bit is at the end of the loop, in each round.

- The empty place. The numbers have 4 bits, and there are 5 places. The carry of the highest bit has to go somewhere. If
  the next bits followed at once, it would be added to the lowest one. So it comes into the fifth place, where both
  numbers have a 0, and leaves the adder clean for the next round.

- When to write. This fifth bit of the sum must not get into the result, or it would be added again. The loop at the top
  gives the signal to write. It has ones at the four places of the number and a 0 at the fifth one.

- The way of this signal. The sum comes back late, so the signal to write it has to be late as well. The folded wire
  behind the loop holds it for 154 generations.
"""

from adder import TICK, serial_adder

from wireworld import Circuit
from wireworld.library import Clock, Delay, Lamp, Memory

# What is added in each round.
STEP = 3
BITS = 4
# One more than the numbers have, for the last carry.
PLACES = BITS + 1


def accumulator(name: str, number: int) -> Circuit:
    """The adder with its result and the number that it adds, and with lamps for the bits of the sum and of the carry."""
    circuit = Circuit(name)

    # The elements. The result is turned around, so that its gates are at the side where the sum comes out.
    result = circuit.add(Memory(0, PLACES, TICK, tap=299, write=True), at=(-21, -24), orientation='r180')
    step = circuit.add(Memory(number, PLACES, TICK), at=(-59, 15))
    adder = circuit.add(serial_adder('Adder'), at=(0, 0), orientation='m180')
    clock = circuit.add(Clock(TICK), at=(-43, 60))
    write = circuit.add(Memory(2**BITS - 1, PLACES, TICK), at=(19, -45))
    wait = circuit.add(Delay(154), at=(77, -47))

    # The connections between them.
    step.Q >> adder.A
    clock.Y >> adder.C
    write.Q >> wait.A
    wait.Y >> result.W
    adder.S >> result.D
    result.Tap >> adder.B

    # What shows it.
    lamp_s = circuit.add(Lamp(3, hold=False), at=(77, 5))
    lamp_carry = circuit.add(Lamp(3, hold=False), at=(-30, 37), orientation='m0')

    adder.S >> lamp_s.A
    adder.Carry >> lamp_carry.A
    result.Q >> circuit.add_output('Q', at=(-62, -23), facing='W')

    circuit.add_label('RESULT', (-18, -34))
    circuit.add_label(f'+{number}', (-40, 6))
    circuit.add_label('WRITE', (32, -53))
    circuit.add_label('CLOCK', (-37, 72))
    circuit.add_label('CARRY', (-52, 45))
    circuit.add_label('SUM', (83, 29))
    return circuit


def results(circuit: Circuit, count: int) -> list[int]:
    """The number that is in the accumulator in each round."""
    delay = circuit.element.variants[0].delay['Q']
    simulation = circuit.simulate()
    simulation.run(count * PLACES * TICK + delay)
    lit = set(simulation.history['Q'])
    return [
        sum(1 << bit for bit in range(PLACES) if (number * PLACES + bit) * TICK + delay in lit)
        for number in range(count)
    ]


circuit = accumulator('Accumulator', STEP)

if __name__ == '__main__':
    print(' '.join(map(str, results(circuit, 2**BITS + 1))))
