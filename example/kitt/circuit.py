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

- The counter is a loop of wire. A single 1 that goes from place to place, and starts again after the last one, is just
  what an electron in a loop does. So there is no clock and no flip-flop, and the time between two outputs is the way
  between them, 30 cells. The loop is as wide as the whole scanner: at the top the light goes to the right, and at the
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

from wireworld import Circuit, Endpoint
from wireworld.element import DIRECTIONS, Element, Period, Port, Variant
from wireworld.grid import CONDUCTOR, HEAD, TAIL, Grid, Point
from wireworld.library import Lamp, Or
from wireworld.wire import around

LAMPS = 8
# From one lamp to the next one, in cells, and so in generations as well.
STEP = 30
# The electrons in the loop, and the distance between them.
ELECTRONS = 6
RHYTHM = 6
# The size of the loop. All the places where a lamp is connected have to be a multiple of RHYTHM from its beginning.
WIDTH, HEIGHT = 246, 31
# How much later a signal at the top gets to its gate than one at the bottom.
LATER = 24


class Loop:
    """A ring counter: a loop of wire with a few electrons, which come to one output after another.

    There2 to There7 are at the top, Back7 to Back2 at the bottom, and Left and Right at the sides.
    """

    def __init__(self) -> None:
        right, bottom = WIDTH - 1, HEIGHT - 1
        # The way of the electrons, without the corners, as they go across there.
        way: list[Point] = [
            *((x, 0) for x in range(1, right)),
            *((right, y) for y in range(1, bottom)),
            *((x, bottom) for x in range(right - 1, 0, -1)),
            *((0, y) for y in range(bottom - 1, 0, -1)),
        ]
        # Where the wires leave it, and in which direction.
        exits: dict[str, tuple[Point, str]] = {'Left': ((0, 18), 'E'), 'Right': ((right, 15), 'W')}
        for number in range(2, LAMPS):
            x = (number - 1) * STEP + 1
            exits[f'There{number}'] = ((x, 0), 'S')
            exits[f'Back{number}'] = ((x, bottom), 'N')

        self.slots = len(way) // RHYTHM
        self.places = {name: way.index(cell) // RHYTHM for name, (cell, _) in exits.items()}
        self.slot = 0

        states = Grid(dict.fromkeys(way, CONDUCTOR))
        for electron in range(ELECTRONS):
            states[way[-electron * RHYTHM]] = HEAD
            states[way[-electron * RHYTHM - 1]] = TAIL

        outputs: dict[str, Port] = {}
        free: set[Point] = set()
        for name, (cell, side) in exits.items():
            dx, dy = DIRECTIONS[side]
            port = (cell[0] + dx, cell[1] + dy)
            # The electron that is at the exit just now is in both wires.
            states[port] = HEAD if states[cell] == HEAD else CONDUCTOR
            outputs[name] = Port(name, (port[0] + 1, port[1] + 1), (dx, dy))
            # The next cell, and those around it, belong to the wire that comes there.
            wire = (port[0] + dx, port[1] + dy)
            free |= {wire, *around(wire)}
        reserved = {point for cell in states for point in around(cell)} - states.keys() - free

        variant = Variant(
            width=WIDTH + 3,
            height=HEIGHT + 2,
            cells=states.map(lambda point: (point[0] + 1, point[1] + 1)),
            reserved=frozenset((x + 1, y + 1) for x, y in reserved),
            inputs={},
            outputs=outputs,
            delay={name: LATER if name.startswith('Back') else 0 for name in outputs},
            period=Period(RHYTHM, RHYTHM),
            clocked=True,
        )
        self.element = Element('Loop', [variant])

    def logic(self) -> None:
        for name, place in self.places.items():
            ahead = self.element.variants[0].delay[name] // RHYTHM
            setattr(self, name, (self.slot + ahead - place) % self.slots < ELECTRONS)
        self.slot += 1


def scanner(name: str) -> Circuit:
    """The lamps from 1 at the left to 8 at the right, all of them inside of the loop."""
    circuit = Circuit(name)
    loop = circuit.add(Loop(), at=(-1, -1))

    def light(signal: Endpoint, x: int, orientation: str = 'r270') -> None:
        lamp = circuit.add(Lamp(3, hold=False), at=(x, 5), orientation=orientation)
        signal >> lamp.A

    light(loop.Left, 5)

    for number in range(2, LAMPS):
        x = (number - 1) * STEP + 1
        both = circuit.add(Or, at=(x - 2, 26))

        getattr(loop, f'There{number}') >> both.A
        getattr(loop, f'Back{number}') >> both.B

        light(both.Y, x + 4)

    light(loop.Right, WIDTH - 29, 'm90')

    circuit.add_label('KITT 2000', (WIDTH // 2 - 17, HEIGHT + 3))
    return circuit


circuit = scanner('Kitt')

if __name__ == '__main__':
    places = Loop().places
    lamps = [{'Left'}, *({f'There{number}', f'Back{number}'} for number in range(2, LAMPS)), {'Right'}]
    for name, slot in sorted(places.items(), key=lambda item: item[1]):
        print(f'{slot * RHYTHM:3}  {" ".join("#" if name in names else "." for names in lamps)}')
