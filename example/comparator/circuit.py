"""A guessing game. A keeps a number, B brings one guess after another, and three lamps tell how each of them was.

    A, the number  ---->  +------------+            +-------------+
    B, the guesses ---->  |   serial   |-- A > B -->| flip-flop   |--+-------------> A > B    the guess was too low
                          | comparator |            +-------------+  |
    clock --+---------->  |            |-- A = B -->| flip-flop   |--|--+----------> A = B    this is it
            |             +------------+            +-------------+  |  |
            |                                              ^         +--+--> Nor --> A < B    the guess was too high
            +----------------------------------------------+

This is how to find a number between 0 and 15 with 4 questions at most: ask for the one in the middle, and each answer leaves only
half of the numbers. With 20 questions there could be a million of them. A search in a sorted list works like
this, and so do many voltmeters: they make a voltage, compare it with the measured one, and halve the step each time. The guesses here
are chosen before the circuit is made. It only compares.

The comparator needs no more than two flip-flops for numbers of any length, as their bits come one after another. The lowest bits
come first, and each pair that differs tells a new answer in place of the old one. So the highest pair that differs has the last word:

    A   1 0 1 1    11
    B   1 1 0 0    12
          | | |
          | | +--- A is greater
          | +----- A is greater
          +------- no, A is less

On the way the answer changes, as here, and nobody should see that. So two D flip-flops take it only when all the bits have been compared, and keep it
until the next guess. The clock gives them the signal, and the same signal starts the next comparison.

"Less" does not need a comparator of its own. When A is neither greater nor equal, there is nothing else left, and a Nor says that.

How it is built in WireWorld:

- The numbers. Both go around in loops of wire. A number has 32 periods of 6 generations, and only the first 8 are for its bits. The rest is empty, and gives
  the lamps the time to be seen. The loop of A is as long as one number, so the same one comes again and again. The one of B has room for
  four guesses.

- The clock. It has one signal in 32 periods, together with the lowest bits. All the three loops start at the same moment and stay
  together for ever, as each round takes exactly as long as the others, or four times as long.

- The time. The answer needs about 40 generations to get through the comparator. The wire of the clock to the flip-flops has loops, so
  that its signal does not come before the answer.

- No wires cross. The clock is at the bottom, and its wire to the upper flip-flop goes around both numbers and over the comparator.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit
from wireworld.library import Clock, FlipFlopD, Lamp, Memory, Nor, SerialComparator

NUMBER = 11
GUESSES = [8, 12, 10, 11]
# The bits that are used, and the periods from one number to the next one.
BITS = 8
PLACES = 32
# The distance between two signals.
STEP = 6
TICK = PLACES * STEP
# The loop of B has room for so many numbers.
COUNT = 4
ANSWERS = {'Greater': 'A > B', 'Less': 'A < B', 'Equal': 'A = B'}


def comparison(name: str, number: int, guesses: list[int]) -> Circuit:
    """The comparator with its numbers and with the lamps. The last guess is repeated when there are less than four."""
    circuit = Circuit(name, period=STEP)
    guesses = guesses + guesses[-1:] * (COUNT - len(guesses))
    bits = sum(guess << place * PLACES for place, guess in enumerate(guesses))

    # The numbers, and what compares them.
    clock = circuit.add(Clock(TICK, pace=STEP), at=(19, 51), orientation='r180')
    a = circuit.add(Memory(number, PLACES, STEP), at=(16, -4))
    b = circuit.add(Memory(bits, COUNT * PLACES, STEP), at=(13, 17))
    comparator = circuit.add(SerialComparator, at=(69, 1))
    greater = circuit.add(FlipFlopD, at=(123, -10), orientation='m180')
    equal = circuit.add(FlipFlopD, at=(128, 47))
    less = circuit.add(Nor, at=(144, 31))

    a.Q >> comparator.A
    b.Q >> comparator.B
    clock.Y >> comparator.Start
    comparator.Greater >> greater.D
    comparator.Equal >> equal.D
    clock.Y >> equal.C
    clock.Y >> greater.C
    greater.Q >> less.A
    equal.Q >> less.B

    # What shows the answer.
    lamps = {place: circuit.add(Lamp(3), at=(163, -10 + 27 * number)) for number, place in enumerate(ANSWERS)}

    greater.Q >> lamps['Greater'].A
    less.Y >> lamps['Less'].A
    equal.Q >> lamps['Equal'].A
    for place, lamp in lamps.items():
        lamp.Y >> circuit.add_output(place, at=(188, lamp.at[1] + 1))

    circuit.add_label(f'A={number}', a)
    circuit.add_label(f'B={",".join(map(str, guesses))}', b)
    circuit.add_label('CLOCK', clock)
    for place, lamp in lamps.items():
        circuit.add_label(ANSWERS[place].replace(' ', ''), lamp)
    return circuit


def answers(circuit: Circuit) -> list[str]:
    """What the lamps say to each guess."""
    delay = circuit.element.variants[0].delay
    simulation = circuit.simulate()
    simulation.run((COUNT + 2) * TICK + max(delay.values()))
    # A guess is answered in the round after it, and the lamps are read in the middle of that.
    return [
        ' and '.join(
            text
            for place, text in ANSWERS.items()
            if (number + 1) * TICK + TICK // 2 + delay[place] in simulation.history[place]
        )
        for number in range(COUNT)
    ]


circuit = comparison('Comparator', NUMBER, GUESSES)

if __name__ == '__main__':
    opts = GetOpt().option('a=i', default=NUMBER).option('b=s', default=','.join(map(str, GUESSES))).parse()
    top = 2**BITS - 1
    guesses = [int(guess) if guess.isdecimal() else -1 for guess in opts.b.split(',')] if opts else []
    if not opts or sys.argv[1:] or len(guesses) > COUNT or not all(0 <= n <= top for n in (opts.a, *guesses)):
        raise SystemExit(f'Usage: circuit.py [-a <0 to {top}>] [-b <1 to {COUNT} such numbers, as 8,12,10,11>]')

    circuit = comparison('Comparator', opts.a, guesses)
    for guess, answer in zip(guesses, answers(circuit), strict=False):
        print(f'A = {opts.a:3}, B = {guess:3}: {answer}')
