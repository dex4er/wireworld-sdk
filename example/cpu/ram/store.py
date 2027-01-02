"""The memory of ram.py with the keyboard. A line is an order for it: 2=13 puts 13 into the cell 2, and 2 asks for the number of this cell.

    line    A1 A0    D       W       Q
    2=13    1  0     1011    1111    what was in the cell 2 before
    2       1  0     0000    0000    13, as 1011

The bits are written here as they come, with the lowest one first, so 13 is 1011. There is an answer to each line. When a number is written, the old one is just on its way out, so nothing is lost
unless you want it. Computers use this to change two numbers: "take this and give me what you have" is a single order, and nobody can come in between.

Between two orders nothing moves in the memory but the numbers in their loops. The next order comes when the one before has gone all the way through, and that takes a multiple of 4 signals,
so that the loops are back at the first bit.
"""

import re
import sys
from collections.abc import Iterable, Iterator
from itertools import islice

from Pyjo.GetOpt import GetOpt
from ram import BITS, CELLS, ram

from wirematrix import Stream
from wirematrix.golly import GollyError
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']


def parse(order: str) -> tuple[int, int | None]:
    """The number of a cell, and what has to be written there."""
    found = re.fullmatch(r'\s*(\d+)\s*(?:=\s*(\d+)\s*)?', order, re.ASCII)
    cell, number = (int(part) if part else None for part in found.groups()) if found else (None, None)
    if cell is None or cell >= CELLS or (number or 0) >= 1 << BITS:
        raise ValueError(
            f'{order.strip()!r} is not as 2=13 or 2, with cells to {CELLS - 1} and numbers to {(1 << BITS) - 1}'
        )
    return cell, number


def signals(cell: int, number: int | None) -> Iterator[dict[str, bool]]:
    """An order, bit by bit."""
    for place in range(BITS):
        yield {
            'A1': bool(cell & 2),
            'A0': bool(cell & 1),
            'W': number is not None,
            'D': bool((number or 0) >> place & 1),
        }


def store(lines: Iterable[str], engine: str, speed: int | None = None) -> Iterator[int]:
    """What comes out of the memory for each line, before the next one is read."""
    stream = Stream(ram('Store'), engine=engine, speed=speed)
    # Until all of the answer is there. The loops have to come around in the meantime.
    pause = -(-stream.behind // BITS) * BITS

    def orders() -> Iterator[dict[str, bool]]:
        for line in lines:
            try:
                order = parse(line)
            except ValueError as error:
                print(error, file=sys.stderr)
                continue
            yield from signals(*order)
            for _ in range(pause):
                yield {}

    answers = stream.answers(orders())
    while bits := [*islice(answers, BITS)]:
        yield sum(answer['Q'] << place for place, answer in enumerate(bits))
        # The pause comes out as well.
        for _ in islice(answers, pause):
            pass


if __name__ == '__main__':
    opts = GetOpt().option('engine=s', choices=ENGINES, default='model').option('speed=i').parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(f'Usage: store.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] < lines as 2=13 or 2')
    try:
        for number in store(sys.stdin, opts.engine, opts.speed):
            print(number, flush=True)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'store.py: {error}') from None
