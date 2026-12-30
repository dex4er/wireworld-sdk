"""The scanner of KITT, the talking car of Knight Rider: a red light that runs there and back on its front.

It is one of the most popular circuits to build at home, and it has a name of its own, a Larson scanner, after the
producer of the series. The usual one has two parts:

- A ring counter, such as the chip 4017. It has a row of outputs, and only one of them is on. With each tick of a clock
  the next one is, and after the last one the first one again.

- Diodes. The light goes there and back, so each lamp has to be lit twice in a round: by one output on the way to the
  right, and by another one on the way back. Two diodes join them, and keep the current of one output from going into
  the other. This is an OR gate. Only the lamps at both ends are lit once, and need none.

                 +--> 2 --> 3 --> 4 --> 5 --> 6 --> 7 --+
      outputs    1    |     |     |     |     |     |   8
                 +--- 2 <-- 3 <-- 4 <-- 5 <-- 6 <-- 7 <-+

How it is built in WireWorld:

- The counter is a loop of wire, which is described in loop.py. There is no clock and no flip-flop, and the time between
  two outputs is the way between them, 30 cells. The loop is as wide as the whole scanner: at the top the light goes to the right, and at the
  bottom it comes back.

- The diodes are Or gates, one at each of the six lamps between the ends. A signal cannot go through the gate
  backwards, or it would get to the other side of the loop and make another light there.

- The tail. The light of KITT does not jump. The bulbs need time to cool down, so a few of them glow behind the one that
  is lit. Here there are six electrons in the loop, one after another. They keep a lamp busy for a while, and then it
  still needs time to go out by itself. All in all it is lit for 86 generations, and the next one follows after 30, so
  most of the time there are two or three.

- The turns. At each end the electrons go down or up the side of the loop, and the last lamp is lit in the middle of this
  way. So the light stays there a bit longer, as if it had to stop before it can go back. The way around the right end is
  longer than around the left one, as the wires are at the left of each lamp. This is why the gates are at the bottom:
  the light that goes to the right has a longer way to its lamp, and the one that comes back a shorter one. So the light
  gets to the left end later and comes back from the right one earlier, and it stops for nearly the same time at both.
"""

from loop import RHYTHM, Exit, Loop

from wireworld import Circuit
from wireworld.library import Lamp, Or

LAMPS = 8
# The lamps between the ends, which get light on the way there and on the way back.
INNER = range(2, LAMPS)
# From one lamp to the next one, in cells, and so in generations as well.
STEP = 30
ELECTRONS = 6
WIDTH, HEIGHT = 246, 31
RIGHT, BOTTOM = WIDTH - 1, HEIGHT - 1


def column(number: int) -> int:
    """Where the wires to a lamp leave the loop, from the left to the right."""
    return (number - 1) * STEP + 1


# The outputs of the counter, with the number of the lamp at the end of the name. The light goes there at the top and back
# at the bottom. From the top a signal has 24 cells more to the gate than from the bottom, and the delay makes up for it.
OUTPUTS = {
    'End1': Exit((0, 18), 'E'),
    **{f'There{number}': Exit((column(number), 0), 'S') for number in INNER},
    'End8': Exit((RIGHT, 15), 'W'),
    **{f'Back{number}': Exit((column(number), BOTTOM), 'N', delay=24) for number in INNER},
}


def scanner(name: str) -> Circuit:
    """The lamps from 1 at the left to 8 at the right."""
    circuit = Circuit(name)

    # The elements: the counter, and a gate for each lamp that gets light from two of its outputs.
    counter = circuit.add(Loop(WIDTH, HEIGHT, ELECTRONS, OUTPUTS), at=(-1, -1)).ports
    gates = {number: circuit.add(Or, at=(column(number) - 2, 26)) for number in INNER}

    # The connections between them.
    for number, gate in gates.items():
        counter[f'There{number}'] >> gate.A
        counter[f'Back{number}'] >> gate.B

    # What shows it: a lamp for each signal. The last one is turned over, as its wire comes from the right.
    signals = [counter['End1'], *(gate.Y for gate in gates.values()), counter['End8']]
    places = [*((column(number) + 4, 'r270') for number in range(1, LAMPS)), (WIDTH - 29, 'm90')]
    for signal, (x, orientation) in zip(signals, places, strict=True):
        lamp = circuit.add(Lamp(3, hold=False), at=(x, 5), orientation=orientation)
        signal >> lamp.A

    circuit.add_label('KITT 2000', (WIDTH // 2 - 17, HEIGHT + 3))
    return circuit


circuit = scanner('Kitt')

if __name__ == '__main__':
    places = Loop(WIDTH, HEIGHT, ELECTRONS, OUTPUTS).places
    for name, place in sorted(places.items(), key=lambda item: item[1]):
        lamps = ['.'] * LAMPS
        lamps[int(name[-1]) - 1] = '#'
        print(f'{place * RHYTHM:3}  {" ".join(lamps)}')
