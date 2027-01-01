"""An adding machine. It adds a number to the result again and again, and shows each result as a digit.

This is what stood on the desk of every shopkeeper and accountant before the computer: a machine that keeps a sum, adds the
next number to it, and always shows how much it is by now. Here the number is the same each time. With 3 it goes through
3, 6, 9, C, F, and then 2, as it has only one digit, and what does not fit is lost. With 1 it counts.

    +-------------------------+
    |                         |
    +--> sum --+--> adder ----+    the accumulator: the new sum takes the place of the old one
               |      ^
               |      +-- step
               |
               +--> 8 --> 4 --> 2 --> 1    the register: at each signal the bits move by one flip-flop
                    |     |     |     |
                  +---------------------+
                  | decoder and display |
                  +---------------------+

There are three parts, and each of them keeps the number in another way: as electrons in a loop, as the states of four flip-flops,
and as bars of light. A computer has the same three: a memory, registers and an output.

How it is built in WireWorld:

- The accumulator works bit by bit. All its numbers go around in loops with 16 places, one bit every 6 generations, and a sum is
  ready in each round of 96 generations. The way of a bit through the adder and back into the loop takes exactly one round, so
  the sum gets to the place where the result has been.

- It has to wait for people. A digit that changes every 96 generations could not be read, and the display alone needs longer than
  that. So the sum is written only in every eighth round. In the others the adder works in vain, and the result goes around
  unchanged. This is up to the loop of the signal to write, which is 8 times as long as the others and has only four ones.

- From one bit after another to all of them at once. The display needs the four bits side by side, each on a wire of its own. Four D
  flip-flops in a row do this, and it is called a shift register: with each signal of the clock every one of them takes the bit of
  the one before it. After four signals the lowest bit, which came first, is in the last one.

- One signal for two things. The bits go into the register only when the four places with the number pass, and the signal
  to write is there just then. So it is the clock of the register too. In the same moment the new sum goes into the loop and the
  old result comes out of it, so the display is always one step behind the accumulator.

- The number is not at the start of the loops, but 5 places later. The bits move through the register for four periods, and
  the display must not look at them in the meantime. It looks every 96 generations as well, and with these places it is always
  at another time.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit
from wireworld.library import BitSequence, FlipFlopD, Memory, SerialAdder, SevenSegment

# What is added each time.
STEP = 3
BITS = 4
# The time from one bit to the next one, in generations.
BIT = 6
# How many bits the loops hold, and in which of the places the lowest bit of the number is.
PLACES = 16
FIRST = 5
# A new result comes once in so many rounds of the loops.
ROUNDS = 8
TICK = ROUNDS * PLACES * BIT


def machine(name: str, number: int) -> Circuit:
    """The accumulator at the top, the register below it, and the display at the bottom."""
    circuit = Circuit(name)

    # The accumulator. Its result is mirrored, so that its gates are at the side where the sum comes out.
    result = circuit.add(Memory(0, PLACES, BIT, tap=36, write=True), at=(121, -66), orientation='m0')
    step = circuit.add(BitSequence(number % 2**BITS << FIRST, PLACES, BIT), at=(103, -69), orientation='r90')
    write = circuit.add(BitSequence((2**BITS - 1) << FIRST, ROUNDS * PLACES, BIT), at=(162, -90), orientation='r270')
    adder = circuit.add(SerialAdder, at=(124, -84))

    step.Q >> adder.A
    result.Tap >> adder.B
    adder.S >> result.D
    write.Q >> result.W

    # The register, from the highest bit at the right to the lowest one, and the display.
    display = circuit.add(SevenSegment, at=(0, 0))
    bits = [circuit.add(FlipFlopD, at=(15 + bit * 39, -20), orientation='r180') for bit in range(BITS)]

    signal = result.Q
    for flip_flop in reversed(bits):
        signal >> flip_flop.D
        write.Q >> flip_flop.C
        signal = flip_flop.Q
    # The bits leave the register at its end, when the next ones come.
    end = circuit.add_output('Q', at=(-2, -14), facing='W')
    signal >> end

    for bit in reversed(range(BITS)):
        bits[bit].Q >> display.ports[f'B{2**bit}']

    # What tells what is what.
    circuit.add_label('SUM', (131, -46), of=result)
    circuit.add_label(f'{number:+}', step)
    circuit.add_label('WRITE', (170, -34), of=write)
    for bit, flip_flop in enumerate(bits):
        circuit.add_label(str(2**bit), flip_flop)
    circuit.add_label('Q', end)
    return circuit


def results(circuit: Circuit, count: int) -> list[int]:
    """The numbers on the display, one for each tick. The register gives each of them away when it takes the next one."""
    delay = circuit.element.variants[0].delay['Q']
    simulation = circuit.simulate()
    simulation.run((count + 1) * TICK + delay)
    lit = set(simulation.history['Q'])
    return [
        sum(1 << bit for bit in range(BITS) if tick * TICK + (FIRST + bit) * BIT + delay in lit)
        for tick in range(1, count + 1)
    ]


circuit = machine('AddingMachine', STEP)

if __name__ == '__main__':
    opts = GetOpt().option('step=i', default=STEP).parse()
    if not opts or sys.argv[1:]:
        raise SystemExit('Usage: circuit.py [--step <number>]')

    circuit = machine('AddingMachine', opts.step)
    print(' '.join(f'{result:X}' for result in results(circuit, 2**BITS + 1)))
