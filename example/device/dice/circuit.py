"""An electronic die. It rolls by itself, stops from time to time, and shows its number with seven lamps as dots.

It is a popular first project with a soldering iron: a few chips, seven diodes, and a button that starts and stops the
rolling. Here nobody presses the button. A generator of pseudo-random bits decides at each tick of the clock whether
the die rolls over to the next face or stays where it is.

    clock ---> generator ---> gate ---> die ---> gates ---> 7 lamps
      |        of bits         ^
      +------------------------+

The generator is the one of example/sequential/pseudo-random, a shift register of 4 bits with two of them coming back. Its bits
repeat after 15 ticks, and the die rolls at each 1:

    0 0 0 0 1 1 1 0 1 1 0 0 1 0 1

So it lies for a while, rolls three times, hesitates, rolls twice, and so on, and then it lies again.

The die has to have six states, one for each face. A register of three bits has eight, so two would have to be left out.
There is a better way, a Johnson counter: three D flip-flops in a loop, with a NOT in one place of it. First it fills up
with ones, and then with zeros, and this takes just six steps:

    Q1 Q2 Q3   A  B  C  D   face     A    the dot in the middle
     .  .  .   .  #  .  .    2       B    two dots at a diagonal
     #  .  .   .  #  #  #    6       C    two dots at the other diagonal
     #  #  .   .  #  #  .    4       D    two dots in the middle of the sides
     #  #  #   #  #  #  .    5
     .  #  #   #  #  .  .    3
     .  .  #   #  .  .  .    1

The dots of a die go in pairs, so four signals are enough for seven lamps. Which state is which face is free to choose,
and this choice makes the gates simple. A is Q3 and C is Q1, with no gate at all. The other two share one NOT:

    D = Q1 and not Q2
    B = not (Q3 and not Q2)

The faces do not come as 1, 2, 3, but in the order 2, 6, 4, 5, 3, 1. The opposite faces of a die add up to 7, and no two
neighbours here do that, so a real die could roll like this, each time over one of its edges.

Is it fair? In 15 ticks there are seven ones, so the die goes once around and one face further. After six such rounds, 90
ticks, each face has been on top 15 times. It is not a secret what comes next, though. For an honest throw, stop it with
your own hand: nobody can hit the same moment twice.

How it is built in WireWorld:

- The gate for the tick is an AND. The tick and the bit have to be there in the same generation. The bit comes each 6
  generations as long as the flip-flop keeps it, so one of its signals always meets the tick.

- The crossings. Wires cannot go over each other here, so the order of the flip-flops is one that needs few
  crossings: each gate stands between the two bits that it needs. There are two left. The one below the die lets the
  tick into the loop of its flip-flops. The one between the lamps is there because the dots of B, C and D lie across each
  other. One pair can go around all the others, and this is the large arch at the top, but the other two have to cross.

- The clock ticks each 360 generations. The loops would let it go nearly three times faster. It is slow for the eyes: the
  signal gets to the last lamp, at the end of the arch, 180 generations after the first one, and a lamp needs 58 more to
  go out. This leaves a third of a tick to see a face as a whole when the die rolls on at once.
"""

from wirematrix import Circuit, Endpoint
from wirematrix.library import And, Clock, Cross, FlipFlopD, Lamp, Nand, Not, Xor

# The time from one tick to the next one, in generations.
TICK = 360
# The rhythm of the flip-flops.
PERIOD = 6
# The signals for the lamps, and what they are worth in dots.
DOTS = {'A': 1, 'B': 2, 'C': 2, 'D': 2}


def generator(name: str) -> Circuit:
    """The clock, but only those of its ticks for which the random bit is 1."""
    circuit = Circuit(name)
    clock = circuit.add(Clock(TICK), at=(-34, -104), orientation='m180')
    mixed = circuit.add(Xor, at=(28, 20), orientation='m0', variant=0)
    inverter = circuit.add(Not, at=(0, 16), orientation='m0', variant=1)
    gate = circuit.add(And, at=(72, 4), variant=0)

    mixed.Y >> inverter.A
    bits = [inverter.Y]

    for number in range(4):
        cell = circuit.add(FlipFlopD, at=(number * 18, 0), orientation='m180', variant=1)

        bits[-1] >> cell.D
        clock.Y >> cell.C
        bits.append(cell.Q)

    clock.Y >> gate.A
    bits[-1] >> gate.B
    gate.Y >> circuit.add_output('T', at=(88, 10))
    bits[-2] >> mixed.A
    bits[-1] >> mixed.B

    circuit.add_label('DICE', (4, -60))
    return circuit


def die(name: str) -> Circuit:
    """It rolls to the next face with each signal on T. The bits go from the right to the left."""
    circuit = Circuit(name, period=PERIOD)
    tick = circuit.add_input('T', at=(74, 44), facing='S')
    first, second, third = (circuit.add(FlipFlopD, at=(x, 0), orientation='m0', variant=1) for x in (48, 24, 0))

    # The loop, and the tick that comes into it.
    inverter = circuit.add(Not, at=(20, 26), variant=1)
    cross = circuit.add(Cross, at=(52, 26), orientation='r270', variant=0)

    first.Q >> second.D
    second.Q >> third.D
    third.Q >> inverter.A
    inverter.Y >> cross.A
    tick >> cross.B
    cross.Y >> first.D
    for cell in (first, second, third):
        cross.Z >> cell.C

    # From the bits to the dots.
    no_second = circuit.add(Not, at=(18, -2), orientation='r270', variant=1)
    nand = circuit.add(Nand, at=(-8, -24), orientation='r270', variant=1)
    both = circuit.add(And, at=(30, -24), variant=0)

    second.Q >> no_second.A
    third.Q >> nand.A
    no_second.Y >> nand.B
    no_second.Y >> both.A
    first.Q >> both.B

    third.Q >> circuit.add_output('A', at=(-20, -38), facing='N')
    nand.Y >> circuit.add_output('B', at=(0, -38), facing='N')
    both.Y >> circuit.add_output('D', at=(36, -38), facing='N')
    first.Q >> circuit.add_output('C', at=(48, -38), facing='N')
    return circuit


def logic(name: str) -> Circuit:
    """The die that rolls by itself, without the lamps."""
    circuit = Circuit(name)
    ticks = circuit.add(generator('Generator'), at=(-126, -38))
    rolling = circuit.add(die('Die'), at=(-22, -38))

    ticks.T >> rolling.T
    for port in (rolling.A, rolling.B, rolling.D, rolling.C):
        port >> circuit.add_output(port.name.split('.')[1], at=(port.at[0], -42), facing='N')
    return circuit


def lamps(circuit: Circuit, a: Endpoint, b: Endpoint, c: Endpoint, d: Endpoint) -> None:
    """The seven dots above the die, each pair of them on a wire of its own."""

    def dot(column: int, row: int, orientation: str = 'r0') -> Endpoint:
        return circuit.add(Lamp(3), at=(-39 + 36 * column, -148 + 36 * row), orientation=orientation).A

    cross = circuit.add(Cross, at=(5, -128), orientation='m0', variant=0)
    top_right = dot(2, 0)

    a >> dot(1, 1)
    b >> dot(2, 2)
    d >> dot(2, 1)
    c >> top_right
    d >> cross.A
    b >> cross.B
    cross.Y >> dot(0, 1, 'm0')
    cross.Z >> dot(0, 0, 'm0')
    c >> dot(0, 2)


def dice(name: str) -> Circuit:
    """The die with its lamps. All that it does is in logic(), and here is only what shows it."""
    circuit = Circuit(name)
    rolling = circuit.add(logic('Logic'), at=(-126, -42))

    lamps(circuit, rolling.A, rolling.B, rolling.C, rolling.D)
    end = circuit.add_output('C', at=(77, -147))
    rolling.C >> end

    circuit.add_label('C', end)
    return circuit


def faces(count: int) -> list[int]:
    """What is on the die at the first ticks."""
    circuit = logic('Logic')
    delay = circuit.element.variants[0].delay
    simulation = circuit.simulate()
    simulation.run(count * TICK + max(delay.values()))
    lit = {name: set(times) for name, times in simulation.history.items()}
    return [sum(dots for name, dots in DOTS.items() if tick * TICK + delay[name] in lit[name]) for tick in range(count)]


circuit = dice('Dice')

if __name__ == '__main__':
    shown = faces(90)
    for start in range(0, len(shown), 15):
        print(' '.join(map(str, shown[start : start + 15])))
    print(', '.join(f'{face}: {shown.count(face)} times' for face in range(1, 7)))
