"""A counter of 8 bits. It counts from 0 to 255 by itself, and then from 0 again.

Counting is one of the first things that a digital circuit has to do. A processor counts its instructions to know
which one is next, a watch counts the vibrations of a crystal to get seconds, and a display counts rows and dots to
know where it is. The counter is the same each time: a clock that ticks, and a row of memories that keep the number.

In the binary system, adding one is simple. The lowest digit always changes. Each next one changes only when all the
digits below it are 1, as they go back to 0 then, and carry one to it:

    0 1 1 1    7
    1 0 0 0    8

So each bit needs two things:

- A T flip-flop, which keeps the digit and changes it to the other one when a signal comes. The lowest one gets each
  tick of the clock, so it is on every other time. The next one is twice slower, and so on: the last one goes through
  its 0 and 1 once in 256 ticks. This is why a counter is a divider of frequency too.

- An AND gate, which makes the carry: it lets the signal go on to the next digit when this one was 1.

    clock ---+-------------- AND ---+-------------- AND --- ...
             |                |     |                |
             +--- T   Q ---+--+     +--- T   Q ---+--+
                           |                      |
                          lamp 1                 lamp 2

There is no input. After the last number the carry of the highest digit has nowhere to go, so all of them are 0 and it
starts anew. In a computer this is an overflow.

How it is built in WireWorld:

- The clock is the large loop at the right. An electron needs 264 generations for one round, and each time it passes
  the corner, a tick goes out to the flip-flops.

- The flip-flops have a faster rhythm. What each of them remembers is an electron in a loop of 6 cells, so one that is
  on sends a signal every 6 generations, 44 of them in a tick. The tick has to come in the same rhythm, and 264 is a
  multiple of 6.

- The carry. Q still has the old digit in the moment when it changes, and that is just what the gate has to know: if
  it was 1, it goes to 0, and there is a carry. The signal comes to the gate in two ways, straight from the clock
  and as the digit from the flip-flop. Both have to be there in the same generation, so the straight way has bends that
  make it longer.

- The speed. A carry needs 36 generations to go from one digit to the next. From 127 to 128 it goes through all of
  them, and the last lamp changes 252 generations after the first one. It is called a ripple counter, as one can see the
  change run along it like a wave. The clock ticks a bit slower than that, so each number is complete before the next
  one begins. It could tick faster and still count well, with a few numbers on their way at the same time, but the
  lamps would never show one of them as a whole.

- The lamps go out by themselves. The signal parts at the side of the outer ring and goes around it both ways. The two
  halves meet at the other side and go into the ring inside, until the last ones meet and are gone. One signal gives
  light for 58 generations, so the 44 that come in a tick keep the lamp lit, and it gets dark soon after the last one.
"""

import sys

from wireworld import Circuit
from wireworld.library import And, Clock, FlipFlopT, Lamp

BITS = 8
# The time for one number, in generations.
TICK = 264
# The distance between two digits, enough for a lamp.
STEP = 27


def counter(name: str) -> Circuit:
    """The number is on Q7 to Q0, with the lowest digit at the right, as it is written."""
    circuit = Circuit(name)
    clock = circuit.add(Clock(TICK), at=(9, -6), orientation='m0')
    circuit.add_label('8-BIT\nCOUNTER', (30, 20))
    carry = clock.Y
    for bit in range(BITS):
        x = -bit * STEP
        digit = circuit.add(FlipFlopT, at=(x, 0), orientation='r90', variant=1)
        lamp = circuit.add(Lamp(3, hold=False), at=(x - 19, 12), orientation='r90')
        output = circuit.add_output(f'Q{bit}', at=(x + 3, 63), facing='S')
        carry >> digit.T
        digit.Q >> lamp.A
        lamp.Y >> output
        weight = str(2**bit)
        circuit.add_label(weight, (x - 9 - 2 * len(weight), 38))
        if bit < BITS - 1:
            gate = circuit.add(And, at=(x - 10, -3), orientation='m0', variant=0)
            carry >> gate.A
            digit.Q >> gate.B
            carry = gate.Y
    return circuit


def numbers(circuit: Circuit, count: int) -> list[int]:
    """The first numbers that it counts, each digit read when its signal comes."""
    delay = circuit.element.variants[0].delay
    simulation = circuit.simulate()
    simulation.run(count * TICK + max(delay.values()))
    lit = {name: set(times) for name, times in simulation.history.items()}
    return [
        sum(1 << bit for bit in range(BITS) if tick * TICK + delay[f'Q{bit}'] in lit[f'Q{bit}'])
        for tick in range(count)
    ]


circuit = counter('Counter')

if __name__ == '__main__':
    ticks = [int(tick) for tick in sys.argv[1:]] or [0, 1, 2, 3, 4, 127, 128, 254, 255, 256, 257]
    counted = numbers(circuit, max(ticks) + 1)
    for tick in ticks:
        lamps = f'{counted[tick]:0{BITS}b}'.replace('0', '.').replace('1', '#')
        print(f'tick {tick:3}  {" ".join(lamps)}  {counted[tick]:3}')
