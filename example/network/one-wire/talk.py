"""Four people write to four others at the same time, and all of it goes through one wire.

Both ends of the wire are the ones of circuit.py, but the signals come from the keyboard, and what the receiver gives goes to the screen. A line has the texts
of all four, with | between them:

    Hello | Hi! | How are you? | SOS

A letter is a number of 8 bits, and its bits go one after another, from the lowest one on, as on a serial cable. A bit stays on its wire for a whole turn of the
switch, so one of the four signals of the turn gets it through. The others belong to the three other calls:

    signal on the wire    1  2  3  4  5  6  7  8  9 ...
    whose it is           0  1  2  3  0  1  2  3  0 ...
    which bit of it       1  1  1  1  2  2  2  2  3 ...

So a letter takes 32 signals, or 192 generations. Four people get their letters just as fast as one would, as the turns of those who are silent stay empty and nobody else may
take them. This is the price of a fixed order, and the reason why computer networks put an address on each piece instead.
"""

import sys
from collections.abc import Iterable, Iterator
from itertools import islice

from exchange import CALLS, STEP, receiver, sender
from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Stream
from wirematrix.golly import GollyError
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']
BITS = 8
# Signals on the way between both switches.
WAY = 20


def line(name: str) -> Circuit:
    """Both ends of the wire and nothing else."""
    circuit = Circuit(name, period=STEP)
    near = circuit.add(sender(), at=(0, 0))
    length = WAY * STEP - near.variant.delay['Y']
    far = circuit.add(receiver(WAY), at=(near.Y.at[0] + length, 3))

    near.Y >> far.A
    for number in range(CALLS):
        circuit.add_input(f'D{number}', at=near.ports[f'D{number}'].at) >> near.ports[f'D{number}']
        far.ports[f'Y{number}'] >> circuit.add_output(f'Y{number}', at=far.ports[f'Y{number}'].at)
    return circuit


def talk(lines: Iterable[str], engine: str, speed: int | None = None) -> Iterator[list[str]]:
    """What the four others get, for each line, before the next one is read."""
    stream = Stream(line('Talk'), engine=engine, speed=speed)
    sizes: list[int] = []

    def signals() -> Iterator[dict[str, bool]]:
        for text in lines:
            texts = [part.strip().encode() for part in text.split('|')]
            if len(texts) > CALLS:
                print(f'there are only {CALLS} people here', file=sys.stderr)
                continue
            texts += [b''] * (CALLS - len(texts))
            size = max(map(len, texts))
            if not size:
                continue
            sizes.append(size)
            for place in range(size * BITS):
                bits = [bool(int.from_bytes(text, 'little') >> place & 1) for text in texts]
                for _ in range(CALLS):
                    yield {f'D{number}': bit for number, bit in enumerate(bits)}
            # Silence, until all of it has gone through the wire.
            for _ in range(stream.behind):
                yield {}

    answers = stream.answers(signals())
    while True:
        # The first answer comes when the line is read, and then it is known how long it is.
        first = next(answers, None)
        if first is None:
            return
        size = sizes.pop(0)
        heard = [first, *islice(answers, size * BITS * CALLS - 1)]
        texts: list[str] = []
        for number in range(CALLS):
            got = 0
            for place in range(size * BITS):
                turn = heard[place * CALLS : (place + 1) * CALLS]
                got |= any(answer[f'Y{number}'] for answer in turn) << place
            texts.append(got.to_bytes(size, 'little').rstrip(b'\0').decode(errors='replace'))
        yield texts
        # The silence comes out as well.
        for _ in islice(answers, stream.behind):
            pass


if __name__ == '__main__':
    opts = GetOpt().option('engine=s', choices=ENGINES, default='model').option('speed=i').parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(
            f'Usage: talk.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] < lines as Hello | Hi! | How are you? | SOS'
        )
    try:
        for texts in talk(sys.stdin, opts.engine, opts.speed):
            for number, text in enumerate(texts):
                print(f'{number}: {text}', flush=True)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'talk.py: {error}') from None
