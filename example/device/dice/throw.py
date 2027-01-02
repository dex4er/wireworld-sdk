"""A die that waits for a hand. Enter throws it, and its number comes back to the screen.

This is the die of circuit.py without the clock and the generator. It rolls to the next face with each signal on T, and somebody else has to send them:

    Enter ---> T ---> die ---> gates ---+---> 7 lamps
                                        |
                                        +---> A B C D ---> the number on the screen

An electronic die with a button works in the same way. As long as the button is down, the die rolls some thousand times in a second, far too fast for
the eyes. It stops where it is when the finger goes up. The circuit is not random at all, the hand is: nobody can hold a button for exactly the same time twice.

Here the time from one Enter to the next one is measured, in microseconds. The die has gone around many times in it, and all the whole rounds change
nothing. Only what is left after the last of them counts, so this is what it gets, with one round more to look at: 6 to 11 signals.

The world of the die stands still while it waits for a hand. So the time has to be measured outside of it, and comes in as a number of signals.

A program sees a die in another way than the eyes. The dots go in pairs, so there are only four signals for seven lamps, and these come out on wires of their
own. What they are worth in dots is added up: A is 1 and each of the others 2.

How it is built in WireWorld:

- The wires out. The lamps have a wire around them, the arch from one corner to the opposite one, and A and C stand at the outer sides. So these two just part
  below the lamps, while B has to cross A, and D has to cross C.

- The speed. What comes back in the loop of the die needs 132 generations, so the signals are so far apart. A lamp needs 58 to go out, but the
  light comes to the last one only after 180, so the lamps flicker while it rolls, as the ones of a real die do. At the end there is a pause until all of them are right.
"""

import re
import sys
import time
from collections.abc import Callable, Iterable, Iterator

from circuit import DOTS, PERIOD, die, lamps
from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Stream
from wirematrix.golly import GollyError
from wirematrix.library import Cross
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']
FACES = 6
# From one roll to the next one, in generations.
ROLL = 132
# So many of them until the light is in the last lamp, and out of the ones that go dark.
REST = 4


def table(name: str) -> Circuit:
    """The die with its lamps, and with wires for those who cannot see them."""
    circuit = Circuit(name, period=PERIOD)
    rolling = circuit.add(die('Die'), at=(-22, -19))
    left = circuit.add(Cross, at=(-17, -38), orientation='r270', variant=0)
    right = circuit.add(Cross, at=(36, -40), orientation='r270', variant=0)

    circuit.add_input('T', at=rolling.T.at, facing='S') >> rolling.T
    rolling.A >> left.A
    rolling.B >> left.B
    rolling.D >> right.A
    rolling.C >> right.B
    rolling.A >> circuit.add_output('A', at=(-44, -33), facing='W')
    left.Z >> circuit.add_output('B', at=(-44, -44), facing='W')
    rolling.C >> circuit.add_output('C', at=(77, -33))
    right.Y >> circuit.add_output('D', at=(77, -38))

    lamps(circuit, left.Y, rolling.B, right.Z, rolling.D)

    for name, pin in circuit.pins.items():
        circuit.add_label(name, pin)
    return circuit


def microseconds() -> int:
    return time.monotonic_ns() // 1_000


def throw(
    lines: Iterable[str],
    engine: str,
    show: Callable[[int], None],
    clock: Callable[[], int] = microseconds,
    speed: int | None = None,
) -> None:
    """Throw the die for each line, and show the face before the next one is read."""
    face = 0

    def signals() -> Iterator[dict[str, bool]]:
        before = clock()
        for line in lines:
            now = clock()
            if not re.fullmatch(r'\s*\d{0,2}\s*', line, re.ASCII):
                print('Enter throws the die, and a number up to 99 rolls it so many times', file=sys.stderr)
                continue
            rolls = int(line) if line.strip() else FACES + (now - before) % FACES
            for _ in range(rolls):
                yield {'T': True}
            for _ in range(REST):
                yield {}
            # Somebody asks for the next signal, so all that the die has said until now is known.
            show(face)
            before = clock()

    for answer in Stream(table('Throw'), period=ROLL, engine=engine, speed=speed).answers(signals()):
        face = sum(dots for name, dots in DOTS.items() if answer[name])


if __name__ == '__main__':
    opts = GetOpt().option('engine=s', choices=ENGINES, default='model').option('speed=i').parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(
            f'Usage: throw.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] < empty lines, or numbers of rolls'
        )
    try:
        throw(sys.stdin, opts.engine, lambda face: print(face, flush=True), speed=opts.speed)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'throw.py: {error}') from None
