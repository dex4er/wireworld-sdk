"""A calculator that adds two digits, with the keyboard and the screen of a real computer.

The other examples have their numbers inside: they are electrons that wait on the wires, or go around in a memory. This
one gets them from the outside while it works, so the adder is a device that a program talks to.

Between both there has to be an interface, as with any device. The keyboard knows digits, and the adder only signals:

- On the way in, each digit becomes 4 bits, one for each wire: 7 is 0111. A 1 is an electron on the end of a wire, and a 0
  is no electron.
- On the way out, the bits of the result do not come together, as the higher ones wait for the carry. Each output is read
  in the generation in which its signal has to be there. An electron is a 1 then, and an empty wire a 0. Nothing in the
  circuit tells that a result is ready, only the number of generations does.

The world stands still while it waits for a line. No generation passes then, so for the adder all the numbers come one
right after the other, however long somebody thinks about the next one.

What moves the electrons is a choice. The model only knows how long each signal takes, and has no cells. The other two are
WireWorld itself: every cell of the adder in each generation, in Python or in Golly.
"""

import re
import sys
from collections import deque
from collections.abc import Iterable, Iterator

from four_bits import BITS, adder
from Pyjo.GetOpt import GetOpt

from wirematrix import Stream
from wirematrix.golly import GollyError
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']


def calculate(lines: Iterable[str], engine: str, speed: int | None = None) -> Iterator[str]:
    """The answer to each line with two digits, before the next line is read."""
    asked: deque[tuple[int, int]] = deque()

    def signals() -> Iterator[dict[str, bool]]:
        for line in lines:
            digits = re.fullmatch(r'\s*(\d)\s*[+ ]\s*(\d)\s*', line, re.ASCII)
            if not digits:
                print('two digits, please, as 7+5', file=sys.stderr)
                continue
            a, b = int(digits[1]), int(digits[2])
            asked.append((a, b))
            wires = {'CarryIn': False}
            for bit in range(BITS):
                wires[f'A{bit}'] = bool(a >> bit & 1)
                wires[f'B{bit}'] = bool(b >> bit & 1)
            yield wires

    outputs = [*(f'S{bit}' for bit in range(BITS)), 'Carry']
    # The lamps would only make it larger, as the result is on the screen.
    calculator = Stream(adder('Calculator', lamps=False), engine=engine, speed=speed, wait=True)
    for answer in calculator.answers(signals()):
        a, b = asked.popleft()
        yield f'{a} + {b} = {sum(answer[name] << bit for bit, name in enumerate(outputs))}'


if __name__ == '__main__':
    opts = GetOpt().option('engine=s', choices=ENGINES, default='model').option('speed=i').parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(
            f'Usage: calculator.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] < lines with two digits, as 7+5'
        )
    try:
        for text in calculate(sys.stdin, opts.engine, opts.speed):
            print(text, flush=True)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'calculator.py: {error}') from None
