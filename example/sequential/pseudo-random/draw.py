"""Random numbers on demand. Each line asks for one, and may tell how large it can be.

A computer has such a device too. A program that needs a number for a game does not think one up, it asks a generator, and this one goes on by a few steps.
Here it is the circuit of circuit.py, and all that leaves it is one bit with each tick, on Q:

    Q   0 0 1 1 | 1 0 1 1 | 0 0 1 0 | ...
          12         13         4

The first bit is worth 1, the next ones 2, 4 and 8. Each number takes four new bits, so it has nothing in common with the one before. The register is
back at its beginning after 15 ticks, and 15 cannot be divided by 2, so in 15 numbers of 4 bits each one from 0 to 14 comes once.

Often another range is needed, 1 to 6 for a die. What is left after the division by 6 is the obvious way, and it is a trap: 15 numbers cannot be shared fairly among 6
faces. With all of them 1, 2 and 3 would come three times, and the others only twice. So the numbers from 12 on are thrown away, and the next ones are taken. Good programs do the same.

Start it again, and the same numbers come. This is a virtue as well: a game can be played once more, and a mistake in a program can be found, as it happens each time. A
real computer starts its generator with something that nobody knows, such as the time between two keys.

Look at the lamps while it works. The four bits are in the register all at once when the first of them leaves, so the lamps know the number three ticks
before the screen does. Who sees inside of such a generator is never surprised, and this is why it is not good for secrets.
"""

import re
import sys
from collections.abc import Iterable, Iterator
from itertools import repeat

from circuit import BITS, generator
from Pyjo.GetOpt import GetOpt

from wirematrix import Stream
from wirematrix.golly import GollyError
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']
# Different numbers, as all ones never come.
STATES = 2**BITS - 1


def draw(lines: Iterable[str], engine: str, speed: int | None = None) -> Iterator[int]:
    """A number for each line, from 1 to the one in the line, or from 0 to 14 for an empty line."""
    # There is nothing to send, as the clock is inside. A slot is a tick.
    bits = Stream(generator('Draw'), engine=engine, speed=speed).answers(repeat({}))

    def number() -> int:
        return sum(next(bits)['Q'] << place for place in range(BITS))

    for line in lines:
        text = line.strip()
        if text and not (re.fullmatch(r'\d{1,2}', text, re.ASCII) and 1 <= int(text) <= STATES):
            print(f'an empty line, please, or a number from 1 to {STATES}', file=sys.stderr)
            continue
        drawn = number()
        if text:
            limit = int(text)
            while drawn >= STATES // limit * limit:
                drawn = number()
            drawn = drawn % limit + 1
        yield drawn


if __name__ == '__main__':
    opts = GetOpt().option('engine=s', choices=ENGINES, default='model').option('speed=i').parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(
            f'Usage: draw.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] < empty lines, or the largest numbers'
        )
    try:
        for drawn in draw(sys.stdin, opts.engine, opts.speed):
            print(drawn, flush=True)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'draw.py: {error}') from None
