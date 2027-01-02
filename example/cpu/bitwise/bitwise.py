"""A filter for the shell that does logic with numbers. The operation is its argument, and each line has the numbers for it:

    $ echo '12 10' | bitwise.py and
    8

Behind it is a single gate. The numbers come to it on two wires, one bit after another, the lowest one first, and so does the answer go away:

    12  ..1100 ---> +-----+
                    | and | ---> ..1000  8
    10  ..1010 ---> +-----+

The gate does one thing and knows nothing about numbers. The wires make it useful: whatever comes in time is its next pair of bits. A filter of the shell is the same in the large. It does one thing with each line, and
knows neither where they come from nor where they go, so filters can be joined as gates are. "nand" is "and" with "not" behind it, for bits, for numbers and for programs:

    $ echo '12 10' | bitwise.py and | bitwise.py not
    247

The wires before and behind the gate are as long as a number of 8 bits. So in the window of Golly both numbers can be seen on their way before they meet.
"""

import re
import sys
from collections.abc import Iterable, Iterator
from itertools import islice

from circuit import BITS, GATES, ROUND, STEP, place
from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, Stream
from wirematrix.golly import GollyError
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']
# How a number is written, by its first two characters.
NOTATIONS = {'0b': f'#0{BITS + 2}b', '0x': f'#0{BITS // 4 + 2}x'}


def single(operation: str) -> Circuit:
    """The gate between long wires."""
    circuit = Circuit(operation.capitalize(), period=STEP)
    gate = place(circuit, operation, at=(ROUND + 12, 0))
    middle = gate.Y.at[1]

    for name, above in (('A', 7), ('B', -7)):
        if name in gate.ports:
            circuit.add_input(name, at=(0, middle - above)) >> gate.ports[name]
    gate.Y >> circuit.add_output('Y', at=(gate.Y.at[0] + ROUND + 6, middle))

    circuit.add_label(operation.upper(), at=(gate.Y.at[0] + 8, middle + 3), of=gate)
    return circuit


def parse(line: str, count: int) -> list[int]:
    """The numbers of a line, as 12, 0x0c or 0b1100."""
    try:
        numbers = [int(text, 0) for text in re.split(r'[\s,]+', line.strip())]
    except ValueError:
        numbers = []
    if len(numbers) != count or not all(0 <= number < 1 << BITS for number in numbers):
        raise ValueError(
            f'{line.strip()!r} is not {count} number{"s" if count > 1 else ""} from 0 to {(1 << BITS) - 1}'
        )
    return numbers


def calculate(operation: str, lines: Iterable[str], engine: str, speed: int | None = None) -> Iterator[str]:
    """The answer to each line, before the next one is read, in the notation of its first number."""
    circuit = single(operation)
    names = list(circuit.input)
    # The next numbers wait until all the bits of the answer are there.
    stream = Stream(circuit, engine=engine, wait=True, together=BITS, speed=speed)
    notations: list[str] = []

    def signals() -> Iterator[dict[str, bool]]:
        for line in lines:
            try:
                numbers = parse(line, len(names))
            except ValueError as error:
                print(error, file=sys.stderr)
                continue
            notations.append(NOTATIONS.get(line.strip()[:2].lower(), 'd'))
            for bit in range(BITS):
                yield {name: bool(number >> bit & 1) for name, number in zip(names, numbers, strict=True)}

    answers = stream.answers(signals())
    while bits := [*islice(answers, BITS)]:
        yield format(sum(answer['Y'] << bit for bit, answer in enumerate(bits)), notations.pop(0))


if __name__ == '__main__':
    opts = GetOpt().option('engine=s', choices=ENGINES, default='model').option('speed=i').parse()
    if not opts or len(sys.argv) != 2 or sys.argv[1].lower() not in GATES:
        raise SystemExit(
            f'Usage: bitwise.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] <{"|".join(GATES)}> < lines with numbers'
        )
    try:
        for answer in calculate(sys.argv[1].lower(), sys.stdin, opts.engine, opts.speed):
            print(answer, flush=True)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'bitwise.py: {error}') from None
