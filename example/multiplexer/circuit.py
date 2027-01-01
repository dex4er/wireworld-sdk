"""Four lighthouses and one lamp. The multiplexer chooses which of them the lamp shows.

    D1  #.#.....  ---> 1 +-----+
                         | MUX |---------> 0 +-----+
    D0  #.......  ---> 0 +-----+             |     |
                            ^                | MUX |---> the lamp
    S0  ----------------+---+                |     |
                        |   v                |     |
    D2  #.#.#...  ---> 0 +-----+         +-> 1 +-----+
                         | MUX |---------+      ^
    D3  ####....  ---> 1 +-----+                |
                                      S1  ------+

    S1  S0    the lamp shows
    0   0     D0, one flash
    0   1     D1, two flashes
    1   0     D2, three flashes
    1   1     D3, a long one

On sea charts each lighthouse has its own rhythm of flashes, so that a sailor knows which one it is. Here four of them shine all the time, each on its own small
lamp at the left, and the large lamp at the right repeats the one that is chosen.

A multiplexer is a switch without moving parts. Two of them take their pairs at the same time, both with the bit S0, and the third one takes one of the two results, with S1. S1 and S0
together are the number of the input, in binary. Each further bit of the number makes twice as many inputs, so 8 of them need 3 bits and 7 switches.

This is how many things share one wire. A telephone line carries a lot of calls, each for a moment in turn, and a chip measures many voltages with one meter. When the number is an
address and the inputs are what is stored, it is a memory that is read.

How it is built in WireWorld:

- The rhythms are written in four loops of wire, with an electron for each moment of light. A loop has 32 places, and they are 6 generations apart. It takes 4 places for
  a flash, as a single electron would be too short to be seen.

- The numbers of the inputs are in two longer loops, one for each bit, with room for four rhythms. S0 has the lowest bits of all the four numbers, and S1 the highest ones.

- All the loops start at the same moment, and the wires are made equal, so the lamp changes to another lighthouse exactly when a rhythm starts.

- No wires cross. S0 has to reach both multiplexers at the left, so it comes from between them, and the upper one is upside down. This is why D1 is above D0. S1 comes from above.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit, Endpoint
from wireworld.library import Lamp, Memory, Multiplexer

CHANNELS = [0, 1, 2, 3]
# What each lighthouse does, moment by moment.
LIGHTS = ['#.......', '#.#.....', '#.#.#...', '####....']
# The distance between two signals, and how many of them make a moment.
STEP = 6
MOMENT = 4
PLACES = MOMENT * len(LIGHTS[0])
ROUND = PLACES * STEP
# The loops of S0 and S1 have room for so many numbers.
COUNT = 4


def long(bits: list[bool], times: int) -> int:
    """The number for a Memory, with each of the bits repeated."""
    ones = (1 << times) - 1
    return sum(ones << place * times for place, bit in enumerate(bits) if bit)


def lighthouses(name: str, channels: list[int]) -> Circuit:
    """The multiplexer with its inputs and with the lamps. The last number is repeated when there are less than four."""
    circuit = Circuit(name, period=STEP)
    channels = channels + channels[-1:] * (COUNT - len(channels))

    def show(signal: Endpoint, x: int, y: int) -> Endpoint:
        lamp = circuit.add(Lamp(1), at=(x, y))
        signal >> lamp.A
        return lamp.Y

    # The rhythms and the numbers of the inputs.
    data = [
        circuit.add(Memory(long([moment == '#' for moment in light], MOMENT), PLACES, STEP), at=(0, y))
        for light, y in zip(LIGHTS, (21, 0, 82, 103), strict=True)
    ]
    select = [
        circuit.add(Memory(long([bool(n >> bit & 1) for n in channels], PLACES), COUNT * PLACES, STEP), at=at)
        for bit, at in enumerate(((-24, 44), (62, -20)))
    ]

    # What chooses.
    low = circuit.add(Multiplexer, at=(66, 27), orientation='m180')
    high = circuit.add(Multiplexer, at=(66, 82))
    last = circuit.add(Multiplexer, at=(98, 53))

    show(data[0].Q, 40, 34) >> low.A
    show(data[1].Q, 40, 13) >> low.B
    show(data[2].Q, 40, 95) >> high.A
    show(data[3].Q, 40, 116) >> high.B
    select[0].Q >> low.S
    select[0].Q >> high.S
    low.Y >> last.A
    high.Y >> last.B
    select[1].Q >> last.S

    # What shows the choice.
    lamp = circuit.add(Lamp(2), at=(126, 59))

    last.Y >> lamp.A
    end = circuit.add_output('Y', at=(146, 60))
    lamp.Y >> end

    for number, memory in enumerate(data):
        circuit.add_label(f'D{number}', memory)
    for bit, memory in enumerate(select):
        circuit.add_label(f'S{bit}', memory)
    circuit.add_label(','.join(map(str, channels)), lamp)
    circuit.add_label('Y', end)
    return circuit


def seen(circuit: Circuit) -> list[str]:
    """What the lamp does in each of the rounds, moment by moment."""
    start = circuit.element.variants[0].delay['Y']
    simulation = circuit.simulate()
    simulation.run(start + COUNT * ROUND)
    moments = range(start, start + COUNT * ROUND, MOMENT * STEP)
    light = ''.join('#' if moment in simulation.history['Y'] else '.' for moment in moments)
    size = len(LIGHTS[0])
    return [light[place : place + size] for place in range(0, len(light), size)]


circuit = lighthouses('Multiplexer', CHANNELS)

if __name__ == '__main__':
    opts = GetOpt().option('channels|c=s', default=','.join(map(str, CHANNELS))).parse()
    known = [str(number) for number in range(len(LIGHTS))]
    channels = [int(n) if n in known else -1 for n in opts.channels.split(',')] if opts else []
    if not opts or sys.argv[1:] or len(channels) > COUNT or -1 in channels:
        raise SystemExit(f'Usage: circuit.py [-c <1 to {COUNT} numbers from 0 to {len(LIGHTS) - 1}, as 0,1,2,3>]')

    circuit = lighthouses('Multiplexer', channels)
    for channel, light in zip(channels, seen(circuit), strict=False):
        print(f'D{channel}  {light}')
