"""The ticker with a keyboard in place of the loop with the text. What is typed comes in at the right end.

    the news ---> A ---> display ---> display ---> ... ---> display ---> Y ---> what has gone by

The displays are the ones of circuit.py. They never knew how long the text is, as each of them only takes over the letter of its neighbour. So the text can be
as long as somebody goes on typing.

On the wire a letter is a moment. Between the keyboard and the sign there has to be somebody who knows the time: a letter becomes the number of its place in a round, and its signal
is sent so many periods after the beginning of the round. At the other end it is the same the other way around. The place in which a signal comes out of the last display tells which
letter it was. Engineers call this pulse-position modulation. The fast infrared ports of laptops had it as well, with 4 places in a round.

The row holds six letters, so the text leaves it six letters later. A row of memories in which everything comes out in the order in which it went in is called a FIFO, first in, first out. When the
input ends, nothing new comes, but what is in the wires goes on, and so the rest comes out as well.

How it is built in WireWorld:

- The alphabet. The shapes of the letters are electrons in the loops of the displays, so they have to be there before the first letter is typed. A round has 16
  places, not enough for all the letters, so the sign knows only 15 of them and the space.

- The start. The signals begin when all that was in the wires at the start is gone, at any point of a round. The first letter has to wait for the beginning of the next one,
  or all the letters would be other ones.

- The end of a line. The world stands still until the next line comes. A letter is complete about 1000 generations after its signal, and by then the next one is already on its way
  in the display. So each line has a space at its end, and time stops when this one has been sent and nobody sees it yet: the last letter of the line stands at the right end, as a whole.
"""

import sys
from collections.abc import Callable, Iterable, Iterator

from circuit import PLACES, ROUND, STEP, TICK, alphabet, row
from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Stream
from wirematrix.font import write
from wirematrix.golly import GollyError
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']
# Enough for HELLO WORLD! and for quite a lot of other words.
KNOWN = 'ADEHILMNORSTUW!'
# The rounds of a letter before the world may stand still, with the one of its signal. The letter before it is complete then, and this one cannot be
# seen. This is so from about 240 generations after the beginning of the letter to 480.
SEEN = 4 * ROUND


def news(name: str, letters: str) -> Circuit:
    """The displays with both ends open."""
    circuit = Circuit(name, period=STEP)
    right, left = row(circuit, letters)

    circuit.add_input('A', at=right.at, facing='E') >> right
    left >> circuit.add_output('Y', at=left.at, facing='W')
    return circuit


def run(lines: Iterable[str], known: str, engine: str, show: Callable[[str], None], speed: int | None = None) -> None:
    """Send each line to the displays, and show what has left them before the next one is read, and the rest at the end."""
    letters = alphabet(known)
    stream = Stream(news('News', letters), engine=engine, speed=speed)
    # Until the first round begins.
    early = -stream.start % ROUND // STEP
    gone: list[str] = []

    def silence(generations: int) -> Iterator[dict[str, bool]]:
        for _ in range(generations // STEP):
            yield {}

    def signals() -> Iterator[dict[str, bool]]:
        yield from silence(early * STEP)
        rest = 0
        for line in lines:
            text = ''.join(letter if letter in letters else letter.upper() for letter in line.rstrip('\n'))
            if unknown := {*text} - {*letters}:
                print(f'the sign has no {" ".join(sorted(unknown))}, only {" ".join(letters.strip())}', file=sys.stderr)
                continue
            for letter in f'{text} ':
                # What is left of the time of the letter before.
                yield from silence(rest)
                for place in range(PLACES):
                    yield {'A': place == letters.index(letter)}
                yield from silence(SEEN - ROUND)
                rest = TICK - SEEN
            # Somebody asks for the next signal, so all that has left the row until now is known.
            # The signal of the last letter is out, but the letter itself still stands at the left end.
            show(''.join(gone[:-1]))
            del gone[:-1]

    for number, answer in enumerate(stream.answers(signals())):
        if answer['Y']:
            gone.append(letters[(number - early) % PLACES])
    show(''.join(gone))


def fits(letters: str) -> bool:
    """Whether there are shapes for all the letters, and places in a round."""
    try:
        return bool(write(letters)) and '\n' not in letters and len(alphabet(letters)) <= PLACES
    except ValueError:
        return False


if __name__ == '__main__':
    opts = (
        GetOpt()
        .option('letters=s', default=KNOWN)
        .option('engine=s', choices=ENGINES, default='model')
        .option('speed=i')
        .parse()
    )
    if not opts or sys.argv[1:] or not fits(opts.letters):
        raise SystemExit(
            f'Usage: news.py [--letters <at most {PLACES - 1} different characters of ASCII>] '
            f'[--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] < lines of text'
        )
    try:
        run(sys.stdin, opts.letters, opts.engine, lambda text: print(text.rstrip(), flush=True), opts.speed)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'news.py: {error}') from None
