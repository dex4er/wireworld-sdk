"""A serial adder. It adds two numbers in the same way as we do on paper, one digit after another.

An adder of many bits usually has a full adder for each of them, as the one of 4 bits in example/basic/full-adder. All of them do
the same, and each one has to wait for the carry of the one before it. So why not take a single one and use it again and
again? The bits of both numbers come one after another, the lowest one first, and with each tick of the clock the adder gets
the next pair:

    A ----------> +-------+
    B ----------> | full  | ----> S
           +----> | adder | --+
           |      +-------+   |
           |                  | carry
           +-- flip-flop <----+
                   ^
    clock ---------+

What we keep in mind when we add on paper is the carry, and here a D flip-flop does it. It takes the carry of one pair of
bits and gives it back together with the next one. This is all the memory that is needed, however long the numbers are.

This is 11 + 14. On paper it goes from the right to the left, and each column is one tick of the clock:

    carry   1 1 1 0 0
    A       0 1 0 1 1    11
    B       0 1 1 1 0    14
    S       1 1 0 0 1    25

The numbers have 4 bits, but they get a fifth one, which is always 0. The last carry needs a place where it can go. It also
leaves the flip-flop empty, so the next numbers can follow at once.

It is slow, as the time grows with the number of bits, but it is small, and that was worth a lot when a gate was a vacuum
tube. The EDSAC, one of the first computers, had such an adder. Its numbers went around as sound in tubes of mercury, and came
out bit by bit anyway. Later many pocket calculators worked with one digit at a time for the same reason.

How it is built in WireWorld:

- The numbers. Each one goes around in a loop of wire of its own. It holds all the bits at once, as a signal needs time to get
  from one place to another. The loop is folded so that a bit takes two rows, and all of them stand in one column. Nothing uses
  them up, so the adder begins anew every 5 ticks, for ever.

- The full adder is made of two half adders. The first one adds A and B, and the second one adds the carry to the result. At
  most one of them has a carry, so an Or is enough to join both.

- The gate of the carry. The flip-flop gives a signal each 6 generations for as long as the carry is 1. The other bits are
  single signals, and they would meet only one of them. The rest would go through the adder alone and come out as wrong
  bits. So an And lets out only the one that comes with a tick of the clock.

- The crossing. The carry has to get back to the start, and the sum has to get out, so their wires cross once.

- The clock. The carry has to be back at the gate before the next tick. It goes through the gate, the second half adder, the
  Or and the crossing, and then into the flip-flop and back, and this takes 108 generations. The clock ticks exactly at this
  pace. With 6 generations less, the next bits would get an old carry. This is why the elements stand so close to each other:
  each cell of this loop costs time with each bit. There is a way without the loop. When both bits are equal, they tell the next
  carry by themselves, and otherwise it stays as it was. The Wireworld computer by David Moore and Mark Owen adds like this, and so
  does the SerialAdder of the library, with a bit every 6 generations.

- The lamps. A sum comes out 97 generations after its bits have come in, when the next ones are already on their way. So the
  lamps of A and B get their signals later, from another place of the loops, and the one of the carry from a long wire. All
  four show one column of the addition at the same time.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import And, BitSequence, Clock, Cross, FlipFlopD, Lamp, Or, Xor

FIRST, SECOND = 11, 14
# One more than the numbers have, for the last carry.
BITS = 5
# The time from one bit to the next one, in generations.
TICK = 108
# The rhythm of the flip-flop.
PERIOD = 6


def half_adder(name: str) -> Circuit:
    """The sum of two bits, and the carry when both are 1."""
    circuit = Circuit(name, period=PERIOD)
    a = circuit.add_input('A', at=(-3, 1))
    b = circuit.add_input('B', at=(-3, 11))
    different = circuit.add(Xor, at=(12, -2), variant=0)
    both = circuit.add(And, at=(13, 10), variant=0)
    cross = circuit.add(Cross, at=(0, 0), variant=0)

    a >> different.A
    a >> cross.A
    b >> cross.B
    b >> both.B
    cross.Z >> different.B
    cross.Y >> both.A
    different.Y >> circuit.add_output('Sum', at=(24, -5))
    both.Y >> circuit.add_output('Carry', at=(24, 10))
    return circuit


def serial_adder(name: str) -> Circuit:
    """The adder itself. C is the clock, and Carry is what it adds to the bits of this tick."""
    circuit = Circuit(name, period=PERIOD)
    clock = circuit.add_input('C', at=(-3, 6))
    a = circuit.add_input('A', at=(-3, 41))
    b = circuit.add_input('B', at=(-3, 53))

    # The full adder.
    first = circuit.add(half_adder('First'), at=(0, 40))
    second = circuit.add(half_adder('Second'), at=(33, 18))
    either = circuit.add(Or, at=(59, 37), variant=0)
    # The way of the carry to the next bits.
    cross = circuit.add(Cross, at=(65, 26), variant=0)
    kept = circuit.add(FlipFlopD, at=(63, 10), orientation='r180', variant=1)
    gate = circuit.add(And, at=(29, 14), orientation='m270', variant=0)

    a >> first.A
    b >> first.B
    gate.Y >> second.A
    first.Sum >> second.B
    second.Carry >> either.A
    first.Carry >> either.B
    second.Sum >> cross.A
    either.Y >> cross.B
    cross.Z >> kept.D
    clock >> gate.A
    clock >> kept.C
    kept.Q >> gate.B
    cross.Y >> circuit.add_output('S', at=(78, 34))
    gate.Y >> circuit.add_output('Carry', at=(-3, 32), facing='W')
    return circuit


def demonstration(name: str, first: int, second: int) -> Circuit:
    """The adder with a clock and two numbers, and with lamps."""
    circuit = Circuit(name)

    # The elements. The second number is upside down, so that both have their lowest bit next to the adder.
    clock = circuit.add(Clock(TICK), at=(-4, -34), orientation='m270')
    a = circuit.add(BitSequence(first, BITS, TICK, tap=99), at=(-62, 14))
    b = circuit.add(BitSequence(second, BITS, TICK, tap=108), at=(-62, 51), orientation='m180')
    adder = circuit.add(serial_adder('Adder'), at=(0, 0))

    # The connections between them.
    a.Q >> adder.A
    b.Q >> adder.B
    clock.Y >> adder.C

    # What shows it: a lamp for each row of the addition.
    lamp_a = circuit.add(Lamp(3), at=(-58, -14), orientation='r270')
    lamp_b = circuit.add(Lamp(3), at=(-40, 78), orientation='m270')
    lamp_carry = circuit.add(Lamp(3), at=(-29, -14), orientation='r270')
    lamp_s = circuit.add(Lamp(3), at=(88, 11))

    a.Tap >> lamp_a.A
    b.Tap >> lamp_b.A
    adder.Carry >> lamp_carry.A
    adder.S >> lamp_s.A
    end = circuit.add_output('S', at=(112, 40))
    adder.S >> end

    circuit.add_label('A', (-46, -21), of=lamp_a)
    circuit.add_label('CARRY', (-26, -21), of=lamp_carry)
    circuit.add_label('B', (-28, 101), of=lamp_b)
    circuit.add_label('S', (97, 4), of=lamp_s)
    circuit.add_label('S', end)
    circuit.add_label('CLOCK', (2, -22), of=clock)
    circuit.add_label(f'{first}+{second}={first + second}', (40, 80))
    return circuit


def add(first: int, second: int, bits: int) -> dict[str, list[bool]]:
    """The bits of the carry and of the sum, from the lowest one."""
    circuit = serial_adder('Adder')
    delay = circuit.element.variants[0].delay
    simulation = circuit.simulate()
    for bit in range(bits):
        given = {'C': True, 'A': bool(first >> bit & 1), 'B': bool(second >> bit & 1)}
        simulation.send(*(name for name, on in given.items() if on), at=bit * TICK)
    simulation.run(bits * TICK + max(delay.values()))
    return {
        name: [bit * TICK + delay[name] in simulation.history[name] for bit in range(bits)] for name in ('Carry', 'S')
    }


circuit = demonstration('SerialAdder', FIRST, SECOND)

if __name__ == '__main__':
    opts = GetOpt().option('a=i', default=FIRST).option('b=i', default=SECOND).parse()
    largest = 2 ** (BITS - 1) - 1
    if not opts or sys.argv[1:] or not all(0 <= number <= largest for number in (opts.a, opts.b)):
        raise SystemExit(f'Usage: circuit.py [-a <0 to {largest}>] [-b <0 to {largest}>]')

    circuit = demonstration('SerialAdder', opts.a, opts.b)

    def row(name: str, bits: list[bool]) -> str:
        return f'{name:7} {" ".join("01"[bit] for bit in reversed(bits))}'

    result = add(opts.a, opts.b, BITS)
    print(row('carry', result['Carry']))
    for name, number in (('A', opts.a), ('B', opts.b)):
        print(f'{row(name, [bool(number >> bit & 1) for bit in range(BITS)])}  {number:3}')
    print(f'{row("S", result["S"])}  {sum(1 << bit for bit, on in enumerate(result["S"]) if on):3}')
