"""A register of 4 bits. It takes a number when the clock says so, and keeps it until the next time.

A flip-flop keeps one bit, and a register is a row of them for a whole number. It is where a processor has all that
it works on right now: the numbers to add, the result, the place in the program, the instruction that is being done.
A register also stands wherever a number has to wait, as at the output to a display or to a printer.

It has a wire for each bit of the number, D3 to D0, and one more for the clock, C. The numbers on the data wires may
change all the time, as other parts of a computer use the same wires. Only the one that comes together with a signal
on C gets into the register, and it stays on the outputs, Q3 to Q0, whatever comes next:

    D  3 1 4 1 5 9 2 6 5 3 5
    C          #
    Q  0 0 0 0 0 5 5 5 5 5 5

There is a D flip-flop for each bit, and all of them get the same signal of the clock. This is the whole trick: all
the bits are taken in the same moment, so they always belong to one number.

How it is built in WireWorld:

- A number is a row of electrons, side by side on four wires. Where a bit is 0, there is no electron, so an empty
  place and the number 0 look the same. It is the clock that tells that a number is there.

- The rhythm. The flip-flops have loops of 6 cells, so the numbers come 6 generations apart, and the register could take
  each one of them. What it keeps comes out as a signal every 6 generations.

- The output is one period late: when the clock comes, Q has the old number still. So one register can take what
  another one has, while that one takes a new number.

- The crossings. The clock has to get to each flip-flop, and the data wires are in its way. In a chip it would go over
  them on another layer of metal. WireWorld is flat, so there is a crossing made of three XOR gates at each bit, the
  round thing before the flip-flop.

- The stairs. The clock gets to each next bit later, here by 36 generations, and the bits of one number would meet the
  clock of another one. Designers of chips know this trouble as clock skew. Here each next flip-flop is 36 cells farther
  to the right, so its data wire is longer by just as much, and the bit comes together with the clock again. The wires
  after the flip-flops are shorter by the same, so all the bits of the result leave together too, as if nothing
  had happened.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit, Connection
from wireworld.library import Cross, FlipFlopD, Lamp

BITS = 4
PERIOD = 6
# The numbers that come one after another, from left to right: the first digits of pi. A "#" is a signal of the clock.
#
# 1. The register is empty at the start, which is 0. It takes 5 and keeps it.
# 2. It takes 8, where all the bits but one are different.
# 3. It takes 0, so all the lamps go out. The digits after it change nothing, as the clock is silent.
#
# The lamps go out 58 generations after the last signal, about 10 numbers, so the clock waits longer than that.
DATA = '314159265358979323846264338327950288'
CLOCK = '....#.............#.............#...'
# From one bit to the next one. The clock needs as many generations as they are apart from left to right.
RIGHT, DOWN = 36, 26


def register(name: str, numbers: str, ticks: str) -> Circuit:
    """The bits from the highest one, at the top, to the lowest one."""
    circuit = Circuit(name, period=PERIOD)
    # The signals wait on long wires: the closest one is the first to come.
    slots = len(numbers)
    start = -slots * PERIOD
    clock = circuit.add_input('C', at=(start, 4))
    signals: dict[str, Connection] = {}
    tick = clock

    for step, bit in enumerate(reversed(range(BITS))):
        x, y = step * RIGHT, step * DOWN
        data = circuit.add_input(f'D{bit}', at=(start, y + 10))
        cross = circuit.add(Cross, at=(x, y))
        cell = circuit.add(FlipFlopD, at=(x + 18, y + 3))

        to_cross = tick >> cross.A
        signals.setdefault('C', to_cross)
        signals[f'D{bit}'] = data >> cross.B
        cross.Z >> cell.D
        cross.Y >> cell.C
        tick = cross.Y

        lamp = circuit.add(Lamp(3, hold=False), at=(BITS * RIGHT, y + 11))
        output = circuit.add_output(f'Q{bit}', at=(BITS * RIGHT + 30, y + 12))

        cell.Q >> lamp.A
        lamp.Y >> output

        circuit.add_label(data.name, data)
        circuit.add_label(output.name, output)
        # What the bit is worth, beside its lamp.
        circuit.add_label(str(2**bit), (BITS * RIGHT + 25, y + 22), of=lamp)

    circuit.add_label('C', clock)

    for slot, (digit, on) in enumerate(zip(numbers, ticks, strict=True)):
        steps = (slots - slot) * PERIOD
        if on == '#':
            signals['C'].put(steps)
        for bit in range(BITS):
            if int(digit) >> bit & 1:
                signals[f'D{bit}'].put(steps)

    return circuit


def result(circuit: Circuit, slots: int) -> str:
    """What the register has, in the same form as DATA."""
    delay = circuit.element.variants[0].delay
    simulation = circuit.simulate()
    simulation.run(max(delay.values()))
    history = simulation.history
    return ''.join(
        str(sum(1 << bit for bit in range(BITS) if delay[f'Q{bit}'] - (slots - slot) * PERIOD in history[f'Q{bit}']))
        for slot in range(slots)
    )


circuit = register('Register', DATA, CLOCK)

if __name__ == '__main__':
    opts = GetOpt().option('data=s', default=DATA).option('clock=s', default=CLOCK).parse()
    if not opts or sys.argv[1:] or not opts.data or set(opts.data) - set('0123456789') or set(opts.clock) - set('.#'):
        raise SystemExit("Usage: circuit.py [--data <digits>] [--clock '<. and #>']")
    slots = len(opts.data)
    ticks = opts.clock[:slots].ljust(slots, '.')

    circuit = register('Register', opts.data, ticks)
    print(f'{circuit.name}, a number each {circuit.period} generations:')
    for name, row in (('D', opts.data), ('C', ticks), ('Q', result(circuit, slots))):
        print(f'  {name} {row}')
