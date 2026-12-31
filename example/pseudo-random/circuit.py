"""A generator of numbers that look random. It goes through 0 to 14 in a mixed order by itself, each of them once.

A digital circuit does the same thing each time, so it cannot throw a die. What it can do is to go through its states
in an order that looks as if there was none. That is good enough for a game, for noise in a synthesizer, for patterns
that test a chip or a line, and for the signals of GPS satellites, which are told apart by such codes. It is not good
for secrets, as who knows a few bits can calculate all the others. The numbers are called pseudo-random.

This is the most popular circuit for it, a linear feedback shift register. It has two parts:

- A shift register: four D flip-flops in a row, each one feeding the next. With each tick of the clock all the bits
  move by one place to the right, and the last one falls out.

- The feedback. The last two bits go back through an XOR and a NOT, and what comes out is the new first bit. So the
  register feeds itself, and never needs anything from outside.

      +------- NOT <------------- XOR <-------+
      |                            ^          |
      |                            |          |
      +--> D  Q ---> D  Q ---> D  Q +-> D  Q -+--> Q
             8         4         2        1

Each bit is used four times before it is gone, so one number follows from another:

    8 4 2 1
    . . . .    0    the last two are the same, so 1 comes in
    # . . .    8    the same again
    # # . .   12    and again
    # # # .   14    now they are different, so 0 comes in
    . # # #    7

Four bits have 16 states, and the circuit visits 15 of them. The one that is missing is 15, all ones. The new bit after
it is 1, so it would stay there for ever. Without the NOT this would be the state of all zeros, and that is the one in
which the circuit starts, so somebody would have to give it a push. The bits to take back matter as well: with the
second and the last one it would repeat itself after 6 steps at most. With the right ones each flip-flop more makes the
row twice longer, and with 32 of them it has over 4 billion numbers.

How it is built in WireWorld:

- The loop. A new bit needs a memory on its way, or it would chase itself. The flip-flop is this memory: it shows the
  old bit until the tick, and takes the new one only with it. What goes around the loop between two ticks has all this
  time to get to the beginning.

- The rhythm. A flip-flop that keeps 1 sends an electron every 6 generations. So the bit that comes back does not have
  to be there at once: one that is a few periods late is the same bit, as long as it keeps the rhythm of 6. This is what
  the small bends in the wires are for.

- The way back. The two bits go over the top to the XOR, which stands at the beginning of the register. With the XOR at the
  end there would be one long wire in place of two, but the circuit would be harder to read: what leaves the gate comes in
  time with the tick, so the tick would have to wait for it, and the first bit would change long after the last one.

- The clock is in the middle. The tick gets to the two flip-flops there after 24 generations, and to the ones at the ends
  after 60. Large chips have a whole tree of wires for the same reason: all the memories should change together. They do
  not have to do it exactly. It is enough that no new bit overtakes the tick, or it would go through two flip-flops at
  once.

- The speed. The longest way from one flip-flop to another is the one from the last to the first, over the top. The clock
  must not tick faster than each 180 generations, or the first flip-flop would take a bit that is too old. It ticks each 264,
  as a lamp needs 58 generations to go out, and each number should be there for a while as a whole.

- The lamps are within the loop, and no wire can get out of it without crossing it. So they are at the end of their
  wires, and only the last bit leaves the circuit. It is enough: the other bits come out as well, one tick after another.
"""

from wireworld import Circuit
from wireworld.library import Clock, FlipFlopD, Lamp, Not, Xor

BITS = 4
# The time for one number, in generations.
TICK = 264
# The distance between two bits. It is a multiple of the rhythm of 6, so the tick keeps it at each of them.
STEP = 36


def generator(name: str) -> Circuit:
    """The bits from the highest one, which is the new one, to the lowest one, which is on Q."""
    circuit = Circuit(name)
    clock = circuit.add(Clock(TICK), at=(-16, 20))
    mixed = circuit.add(Xor, at=(12, -30), orientation='m0', variant=0)
    inverter = circuit.add(Not, at=(0, -30), orientation='m0', variant=1)

    mixed.Y >> inverter.A
    bits = [inverter.Y]

    for number in range(BITS):
        x = number * STEP
        cell = circuit.add(FlipFlopD, at=(x, 0), variant=1)

        bits[-1] >> cell.D
        clock.Y >> cell.C
        bits.append(cell.Q)

        lamp = circuit.add(Lamp(3, hold=False), at=(x + 11, -24), orientation='r270')
        cell.Q >> lamp.A

        # What the bit is worth, below its lamp.
        circuit.add_label(str(2 ** (BITS - 1 - number)), (x + 21, 4), of=lamp)

    output = circuit.add_output('Q', at=(BITS * STEP + 4, 8))

    bits[-2] >> mixed.B
    bits[-1] >> mixed.A
    bits[-1] >> output

    circuit.add_label('RANDOM\nNUMBERS', (4, 48))
    circuit.add_label('Q', output)
    return circuit


def numbers(circuit: Circuit, count: int) -> list[int]:
    """The first numbers, put together from the bits that leave the last flip-flop in the next ticks."""
    delay = circuit.element.variants[0].delay['Q']
    ticks = range(count + BITS)
    simulation = circuit.simulate()
    simulation.run(delay + len(ticks) * TICK)
    times = set(simulation.history['Q'])
    out = [delay + tick * TICK in times for tick in ticks]
    return [sum(1 << bit for bit in range(BITS) if out[tick + bit]) for tick in range(count)]


circuit = generator('Random')

if __name__ == '__main__':
    for tick, number in enumerate(numbers(circuit, 2**BITS)):
        lamps = f'{number:0{BITS}b}'.replace('0', '.').replace('1', '#')
        print(f'tick {tick:2}  {" ".join(lamps)}  {number:2}')
