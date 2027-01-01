"""Answers a ping from a real network, with the circuit of echo.py.

A message of ICMP comes to the standard input, and the reply goes to the standard output:

    $ printf '\\x08\\0\\xe5\\xca\\x12\\x34\\0\\1' | pong.py | xxd
    00000000: 0000 edca 1234 0001                      .....4..

socat takes such messages from the network, starts this program for each of them, and sends back what it writes:

    socat -t 5 -b 65536 IP4-RECVFROM:1,fork 'EXEC:.venv/bin/python pong.py'

1 is the number of ICMP in a packet of IP. The system takes the header of IP away and makes a new one for the reply, with both addresses swapped, so the circuit never sees them.

The circuit answers everything as if it was a request. What is none gets no answer here, before it comes to the circuit. Otherwise it would answer replies too, and when a computer pings itself, also its own ones, for ever.
"""

import os
import sys
from collections.abc import Iterator
from itertools import islice

from echo import WORD, echo
from Pyjo.GetOpt import GetOpt

from wireworld import Stream
from wireworld.golly import GollyError
from wireworld.stream import StreamError

ENGINES = ['model', 'python', 'bgolly', 'golly']
REQUEST = bytes([8, 0])
HEADER = 8


def answer(message: bytes, engine: str = 'model', speed: int | None = None) -> bytes:
    """The reply to a request, and nothing to any other message."""
    if len(message) < HEADER or not message.startswith(REQUEST):
        return b''
    number, size = int.from_bytes(message, 'little'), 8 * len(message)

    def signals() -> Iterator[dict[str, bool]]:
        for bit in range(size):
            yield {'A': bool(number >> bit & 1), 'Start': not bit}
        # The last word is still on its way.
        for _ in range(WORD):
            yield {}

    answers = Stream(echo(), engine=engine, speed=speed).answers(signals())
    bits = (output['Y'] for output in islice(answers, WORD, None))
    return sum(bit << place for place, bit in enumerate(bits)).to_bytes(len(message), 'little')


if __name__ == '__main__':
    opts = GetOpt().option('engine=s', choices=ENGINES, default='model').option('speed=i').parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(f'Usage: pong.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] < a message of ICMP')
    message = sys.stdin.buffer.read()
    try:
        reply = answer(message, opts.engine, opts.speed)
    except (GollyError, StreamError) as error:
        raise SystemExit(f'pong.py: {error}') from None
    if reply:
        # In a single piece, as each one would be a packet of its own.
        sys.stdout.buffer.write(reply)
        sys.stdout.buffer.flush()
        peer, sequence = os.environ.get('SOCAT_PEERADDR', 'somebody'), int.from_bytes(reply[6:8])
        print(f'{len(reply)} bytes to {peer}, number {sequence}', file=sys.stderr)
