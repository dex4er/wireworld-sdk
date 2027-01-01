"""Four telegraph operators share one wire. Each of them sends a letter in Morse code, over and over again, all at the same time.

    H  #.#.#.#...  --+                              +-->  H
    E  #.........  --+-- one signal of each, ------ +-->  E
    A  #.###.....  --+   in turn                    +-->  A
    R  #.###.#...  --+                              +-->  R

A wire is expensive, when it goes to another town, and nobody can send as fast as it could carry. So the time is shared: a switch at each end goes around all
the operators, both in the same rhythm, and each pair has the wire for a moment and then waits for its next turn. This is time-division multiplexing.

Emile Baudot built such switches in the 1870s, driven by clockwork, for a few telegraphs on one line. In 1962 the T1 lines did the same with 24 telephone calls, each cut into 8000 pieces per
second. No one hears that the others are there, as the next piece comes before the ear notices that one is missing. Here it is the lamp that has to last from one signal to the next one.

The lamps at the left show what each operator sends, and the ones at the right what comes out at the other end. In between there is one row of cells.

How it is built in WireWorld:

- Each letter is in a loop of wire with 80 places, 6 generations apart. A dot takes 8 places and a dash 24. The wire has room for one signal in 6 generations too, so
  each letter could fill it alone. Three of four of its signals are thrown away, and the light still shows which places were full.

- A dot is long enough for two turns of each switch. So it does not matter when it begins: each caller has two signals in it.

- On the way from one switch to the other there are always 30 signals. The counter of the receiver is behind by just as many. The wire is as long as it takes for that, together with the
  way through the sender.
"""

import sys

from exchange import CALLS, ORDER, STEP, receiver, sender
from Pyjo.GetOpt import GetOpt

from wireworld import Circuit
from wireworld.library import Lamp, Memory

LETTERS = 'HEAR'
# The ones that are not too long: a dash is as long as three dots, and the parts are a dot apart.
MORSE = {
    'A': '#.###',
    'D': '###.#.#',
    'E': '#',
    'H': '#.#.#.#',
    'I': '#.#',
    'M': '###.###',
    'N': '###.#',
    'R': '#.###.#',
    'S': '#.#.#',
    'T': '###',
    'U': '#.#.###',
}
# With the pause between two letters, of three dots.
DOTS = 10
# How many signals a dot is long.
DOT = 2 * CALLS
ROUND = DOTS * DOT * STEP
# Signals on the way between both switches.
WAY = 30


def code(letter: str) -> int:
    """The number for a Memory with this letter."""
    signals = ''.join(dot * DOT for dot in MORSE[letter])
    return sum(1 << place for place, signal in enumerate(signals) if signal == '#')


def one_wire(name: str, letters: str) -> Circuit:
    """The operators with their letters, from the top to the bottom, and both ends of the wire."""
    circuit = Circuit(name, period=STEP)
    near = circuit.add(sender(), at=(86, 75))
    # The wire takes what the way through the sender leaves.
    length = WAY * STEP - near.variant.delay['Y']
    far = circuit.add(receiver(WAY), at=(near.Y.at[0] + length, 78))

    near.Y >> far.A

    operators = [
        circuit.add(Memory(code(letter), DOTS * DOT, STEP), at=at, orientation=turn)
        for letter, at, turn in zip(
            letters, ((0, 0), (0, 44), (0, 88), (0, 132)), ('r0', 'r0', 'm180', 'm180'), strict=True
        )
    ]
    # The lamps of the upper two are above the wires, and the ones of the others below.
    sent = [
        circuit.add(Lamp(1), at=(34, operator.Q.at[1] - above), orientation=turn)
        for operator, above, turn in zip(operators, (10, 10, 1, 1), ('m180', 'm180', 'r0', 'r0'), strict=True)
    ]
    seen = [circuit.add(Lamp(2), at=(far.Y0.at[0] + 40, y)) for y in (49, 79, 113, 143)]

    for letter, number, operator, lamp, light in zip(letters, ORDER, operators, sent, seen, strict=True):
        operator.Q >> lamp.A
        lamp.Y >> near.ports[f'D{number}']
        far.ports[f'Y{number}'] >> light.A
        end = circuit.add_output(f'Y{number}', at=(light.Y.at[0] + 6, light.Y.at[1]))
        light.Y >> end
        circuit.add_label(letter, lamp)
        circuit.add_label(letter, light)
        circuit.add_label(f'Y{number}', end)
    return circuit


def received(circuit: Circuit) -> list[str]:
    """What the lamps at the right do in a whole round of the letters, dot by dot."""
    delay = circuit.element.variants[0].delay
    simulation = circuit.simulate()
    simulation.run(2 * ROUND + max(delay.values()))
    lights: list[str] = []
    for name in circuit.output:
        starts = [ROUND + delay[name] + dot * DOT * STEP for dot in range(DOTS)]
        lights.append(
            ''.join(
                '#' if any(s <= time < s + DOT * STEP for time in simulation.history[name]) else '.' for s in starts
            )
        )
    return lights


circuit = one_wire('OneWire', LETTERS)

if __name__ == '__main__':
    opts = GetOpt().option('letters|l=s', default=LETTERS).parse()
    letters = opts.letters.upper() if opts else ''
    if not opts or sys.argv[1:] or len(letters) != CALLS or set(letters) - set(MORSE):
        raise SystemExit(f'Usage: circuit.py [-l <{CALLS} letters of {"".join(MORSE)}>]')

    circuit = one_wire('OneWire', letters)
    for light in received(circuit):
        print(next((letter for letter, dots in MORSE.items() if dots == light.rstrip('.')), '?'), light)
