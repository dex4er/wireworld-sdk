"""A filter for the shell that adds and subtracts. The operation is its argument, and each line has two numbers:

    $ echo '13 6' | arithmetic.py add
    19
    $ echo '6 13' | arithmetic.py sub
    -7

The numbers come on two wires, one bit after another, the lowest one first, and so does the answer go away. This is the order in which we add on paper, and for the same reason: what is carried or
borrowed goes from the right to the left, so each place can be done as soon as its digits are there. Nobody has to wait for the whole number.

Each number has 8 bits and a place more. The adder needs it for the last carry, and for the subtractor A has a 1 there, which tells in the answer whether it is below zero.

The wires before and behind the element are as long as a number. So in the window of Golly both numbers can be seen on their way before they meet.
"""

import re
import sys
from collections.abc import Iterable, Iterator
from itertools import islice

from circuit import OPERATIONS, PLACES, ROUND, STEP, TOP
from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Stream
from wirematrix.golly import GollyError
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']
# How a number is written, by its first two characters.
NOTATIONS = {'0b': '#b', '0x': '#x'}


def single(operation: str) -> Circuit:
    """The element between long wires."""
    circuit = Circuit(operation.capitalize(), period=STEP)
    kind, output, _ = OPERATIONS[operation]
    element = circuit.add(kind, at=(ROUND + 12, 0), variant=1)
    answer = element.ports[output]
    end = answer.at[0] + ROUND + 6

    circuit.add_input('A', at=(0, element.A.at[1] - 6)) >> element.A
    circuit.add_input('B', at=(0, element.B.at[1] + 6)) >> element.B
    answer >> circuit.add_output(output, at=(end, answer.at[1]))

    circuit.add_label(operation.upper(), at=(answer.at[0] + 20, answer.at[1] + 3), of=element)
    return circuit


def parse(line: str) -> tuple[int, int]:
    """The two numbers of a line, as 12, 0x0c or 0b1100."""
    try:
        a, b = (int(text, 0) for text in re.split(r'[\s,]+', line.strip()))
    except ValueError:
        a = b = -1
    if not 0 <= a < TOP or not 0 <= b < TOP:
        raise ValueError(f'{line.strip()!r} is not 2 numbers from 0 to {TOP - 1}')
    return a, b


def calculate(operation: str, lines: Iterable[str], engine: str, speed: int | None = None) -> Iterator[str]:
    """The answer to each line, before the next one is read, in the notation of its first number."""
    _, output, loan = OPERATIONS[operation]
    # The next numbers wait until all the bits of the answer are there.
    stream = Stream(single(operation), engine=engine, wait=True, together=PLACES, speed=speed)
    notations: list[str] = []

    def signals() -> Iterator[dict[str, bool]]:
        for line in lines:
            try:
                a, b = parse(line)
            except ValueError as error:
                print(error, file=sys.stderr)
                continue
            notations.append(NOTATIONS.get(line.strip()[:2].lower(), 'd'))
            for place in range(PLACES):
                yield {'A': bool((a + loan) >> place & 1), 'B': bool(b >> place & 1)}

    answers = stream.answers(signals())
    while bits := [*islice(answers, PLACES)]:
        number = sum(answer[output] << place for place, answer in enumerate(bits))
        yield format(number - loan, notations.pop(0))


if __name__ == '__main__':
    opts = GetOpt().option('engine=s', choices=ENGINES, default='model').option('speed=i').parse()
    if not opts or len(sys.argv) != 2 or sys.argv[1].lower() not in OPERATIONS:
        raise SystemExit(
            f'Usage: arithmetic.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] <{"|".join(OPERATIONS)}> < lines with numbers'
        )
    try:
        for answer in calculate(sys.argv[1].lower(), sys.stdin, opts.engine, opts.speed):
            print(answer, flush=True)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'arithmetic.py: {error}') from None
