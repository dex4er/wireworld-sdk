"""An RS flip-flop: a memory of one bit.

The gates of the other examples forget: what comes out depends only on what comes in at that moment.
A flip-flop remembers. A signal on S (set) turns it on, and it stays on long after that signal is gone,
until another one comes on R (reset).

How can wires remember anything? An electron that gets into a loop goes around in it for ever, and so the
loop is the memory: with an electron it is on, without one it is off. Each time the electron goes by the
way out, a copy of it leaves through Q, which is why Q is not one signal but a row of them.

- S puts an electron into the loop. When there is one already, both meet at the same place and make one,
  so a second signal on S changes nothing.
- R lights three cells in a row beside the loop, in the very moment when the electron goes by. In WireWorld
  a cell gets an electron only from one or two heads around it, never from three or more, so the electron
  has no next cell to go to, and it is gone. When the loop is empty, there is nothing to stop.

A Lamp from the other examples is such a loop too, but nothing can put it out. It shows one result, and here
is a row of them, so there are no lamps: look at the signals on the wires.

Everything depends on time. The electron is back at the same place once in 4 generations, or in 6 in the
larger loop, and a signal on S or R has to come exactly then. So all the signals keep that pace, and time
goes in slots of 4 or 6 generations.
"""

import sys

from wireworld import Circuit, choose
from wireworld.library import FlipFlopRS

# What comes in, one character for each slot, from the first one on the left. A "#" is a signal.
SIGNALS = {
    # Turned on, then turned on twice in a row, and at last at the same time as it is turned off.
    'S': '..#........##.....#.',
    'R': '.......#.......#..#.',
}
SLOTS = len(SIGNALS['S'])


def memory(name: str, period: int, variant: int) -> Circuit:
    """A flip-flop at the end of two long wires, with the signals on their way to it."""
    circuit = Circuit(name, period=period)
    # The period alone would choose the variant as well, but later, when the circuit is compiled. With both given,
    # the places of its ports are known at once, and all the rest can be in line with them.
    flip_flop = circuit.add(FlipFlopRS, at=(0, 0), variant=variant)
    (_, row_s), (_, row_r), (_, row_q) = (port.at for port in (flip_flop.S, flip_flop.R, flip_flop.Q))

    # A signal moves by one cell in each generation, so a wire is a line of time: what is farther from the
    # flip-flop comes to it later. This is the length that all the slots take.
    length = SLOTS * period
    s = circuit.add_input('S', at=(-length, row_s))
    r = circuit.add_input('R', at=(-length, row_r))
    # The wire of Q is long only to have more of its signals in the picture.
    q = circuit.add_output('Q', at=(length // 2, row_q))

    wires = {'S': s >> flip_flop.S, 'R': r >> flip_flop.R}
    flip_flop.Q >> q

    for wire_name, wire in wires.items():
        for slot, char in enumerate(SIGNALS[wire_name]):
            if char == '#':
                # The first slot is the closest to the flip-flop, so the farthest from the pin.
                wire.put((SLOTS - slot) * period)

    for text, place in (('S', s), ('R', r), ('Q', q), ('RS', flip_flop)):
        circuit.add_label(text, place)
    return circuit


def result(circuit: Circuit) -> str:
    """What comes out, in the same form as SIGNALS."""
    shape = circuit.element.variants[0]
    assert circuit.period
    # A signal that is on the pin in the generation 0 comes out after the delay of the circuit. The last slot
    # is one period ahead of it, the one before two, and so on.
    first = shape.delay['Q'] - SLOTS * circuit.period
    simulation = circuit.simulate()
    simulation.run(shape.delay['Q'] - 1)
    times = simulation.history['Q']
    return ''.join('#' if first + slot * circuit.period in times else '.' for slot in range(SLOTS))


circuits = [
    # The same element, but two shapes of it: a loop of 4 cells and one of 6. The first is faster. The second
    # is smaller, and has no electrons at all when it is off.
    memory('FlipFlopOf4', period=4, variant=0),
    memory('FlipFlopOf6', period=6, variant=1),
]

if __name__ == '__main__':
    # Only the circuits named in the arguments, if there are any.
    circuits = choose(circuits, sys.argv[1:])
    for circuit in circuits:
        print(f'{circuit.name}, a slot has {circuit.period} generations:')
        for name, slots in (*SIGNALS.items(), ('Q', result(circuit))):
            print(f'  {name} {slots}')
