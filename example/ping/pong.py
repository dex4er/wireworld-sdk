r"""Answers pings from a real network, with the circuit of echo.py.

With --listen it waits for messages of ICMP on a port of UDP, and sends the reply to each of them back:

    pong.py --listen 7777

A program that reads pings from the network has to be root, and often in a container too, far from the window of Golly. So socat does only this, and hands each message over in a datagram:

    socat -t 60 -b 65536 IP4-RECVFROM:1,fork,setsockopt-socket=255:1:xfffeffff UDP4:127.0.0.1:7777

1 is the number of ICMP in a packet of IP, and the long option lets only requests of ping through. The system takes the header of IP away and makes a new one for the reply, with both addresses swapped, so the circuit never sees them. A datagram of UDP is a single
piece, as a ping is, and nobody has to tell where one ends.

There is one circuit for all the pings. It stands still until the next one comes, and when they come faster than it works, they wait in a row.

Without --listen a single message comes to the standard input, and the reply goes to the standard output:

    $ printf '\x08\0\xe5\xca\x12\x34\0\1' | pong.py | xxd
    00000000: 0000 edca 1234 0001                      .....4..

The circuit answers everything as if it was a request. What is none gets no answer here, before it comes to the circuit. Otherwise it would answer replies too, and when a computer pings itself, also its own ones, for ever.
"""

import re
import sys
from collections import deque
from collections.abc import Iterator
from contextlib import closing
from functools import partial
from itertools import islice

import Pyjo.IOLoop
from echo import WORD, echo
from Pyjo.GetOpt import GetOpt
from Pyjo.IOLoop.Datagram import Datagram

from wireworld import Stream
from wireworld.golly import GollyError
from wireworld.stream import StreamError

ENGINES = ['model', 'python', 'bgolly', 'golly']
REQUEST = bytes([8, 0])
HEADER = 8


class Pong:
    """The circuit at work, which stands still between two messages."""

    def __init__(self, engine: str = 'model', speed: int | None = None) -> None:
        stream = Stream(echo(), engine=engine, speed=speed)
        self._behind = stream.behind
        self._message = b''
        self._answers = stream.answers(self._signals())
        # Now it has started, and a window is open.
        next(self._answers)

    def _signals(self) -> Iterator[dict[str, bool]]:
        # As much silence as the first answer needs to come out.
        yield from ({} for _ in range(1 + self._behind))
        while True:
            number = int.from_bytes(self._message, 'little')
            for bit in range(8 * len(self._message)):
                yield {'A': bool(number >> bit & 1), 'Start': not bit}
            # And as much as the last bit needs. Only then the next message is taken.
            yield from ({} for _ in range(WORD + self._behind))

    def reply(self, message: bytes) -> bytes:
        """The reply to a request, and nothing to any other message."""
        if len(message) < HEADER or not message.startswith(REQUEST):
            return b''
        self._message = message
        # The silence before the message comes out first, and the reply begins a word later than the request.
        deque(islice(self._answers, self._behind + WORD), maxlen=0)
        bits = islice(self._answers, 8 * len(message))
        return sum(output['Y'] << place for place, output in enumerate(bits)).to_bytes(len(message), 'little')

    def close(self) -> None:
        self._answers.close()


def note(reply: bytes, *_: object) -> None:
    print(f'{len(reply)} bytes, number {int.from_bytes(reply[6:8])}', file=sys.stderr, flush=True)


def serve(pong: Pong, address: str, port: int) -> None:
    """Answers what comes to the port, one message after another. The next ones wait in the socket."""
    failures: list[GollyError] = []

    def answer(server: Datagram, message: bytes, peer: tuple[str, int]) -> None:
        try:
            if reply := pong.reply(message):
                server.send(reply, peer, partial(note, reply))
        except GollyError as error:
            failures.append(error)
            Pyjo.IOLoop.singleton.stop()

    def failed(_: Datagram, error: object) -> None:
        # As with a reply that is too large for a datagram.
        print(f'pong.py: {error}', file=sys.stderr, flush=True)

    with Datagram() as server:
        server.on('message', answer)
        server.on('error', failed)
        server.bind(address=address, port=port)
        print(f'waiting on {address}:{server.port}', file=sys.stderr, flush=True)
        Pyjo.IOLoop.start()
    if failures:
        raise failures[0]


if __name__ == '__main__':
    opts = (
        GetOpt()
        .option('engine=s', choices=ENGINES, default='model')
        .option('listen=s', default='')
        .option('speed=i')
        .parse()
    )
    place = re.fullmatch(r'(?:([^:]+):)?(\d{1,5})', opts.listen) if opts and opts.listen else None
    if not opts or sys.argv[1:] or (opts.listen and not place):
        raise SystemExit(
            f'Usage: pong.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] [--listen [<address>:]<port>] [< a message of ICMP]'
        )
    try:
        with closing(Pong(opts.engine, opts.speed)) as pong:
            if place:
                serve(pong, place[1] or '127.0.0.1', int(place[2]))
            elif reply := pong.reply(sys.stdin.buffer.read()):
                sys.stdout.buffer.write(reply)
                sys.stdout.buffer.flush()
                note(reply)
    except KeyboardInterrupt:
        pass
    except (GollyError, OSError, OverflowError, StreamError) as error:
        raise SystemExit(f'pong.py: {error}') from None
