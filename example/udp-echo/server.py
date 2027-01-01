r"""Answers packets of UDP from a real network, with the circuit of swap.py.

With --listen it waits for packets on a port, and sends the reply to each of them back:

    server.py --listen 7777

A program gets only the data of a datagram from its system, and the headers stay hidden. Here the circuit does the work of the system, so it needs the whole packets. They come from a TUN, a network card that is only a program: what the
system sends to this network can be read there, and what is written there comes to the system as if from a cable. This needs Linux and root, so socat does it in a container, and hands each packet over in a datagram:

    socat TUN:10.7.0.1/24,iff-up,iff-no-pi UDP4-DATAGRAM:127.0.0.1:7777

The computer on this side of the cable is 10.7.0.1, and the circuit is the one on the other side. It has no address of its own. It answers for all the others in the network, as it only swaps what is in the packet.

There is one circuit for all the packets. It stands still until the next one comes, and when they come faster than it works, they wait in a row.

Without --listen a single packet comes to the standard input, and the reply goes to the standard output.

The circuit swaps the same bits in each packet, whatever they mean there. What is not for it gets no answer here, before it comes to the circuit: another protocol, another port, a header with options, where the ports are at another
place, and a fragment, which may have no ports at all. A packet that comes from the port 7 gets none either. It is from another server of this kind, and the two would send it to each other for ever.
"""

import re
import sys
from collections import deque
from collections.abc import Iterator
from contextlib import closing
from functools import partial
from itertools import islice

import Pyjo.IOLoop
from circuit import ECHO, HEADERS, UDP, fields
from Pyjo.GetOpt import GetOpt
from Pyjo.IOLoop.Datagram import Datagram
from swap import LATE, echo

from wireworld import Stream
from wireworld.golly import GollyError
from wireworld.stream import StreamError

ENGINES = ['model', 'python', 'bgolly', 'golly']
# Version 4, and a header of 5 words, which has no options.
PLAIN = 0x45
# The bits of the header that only a fragment has: that more follow, and its place.
FRAGMENT = 0x3FFF
# The first address that belongs to a group and not to a computer.
GROUPS = 224


def asks(packet: bytes) -> bool:
    """Whether the packet is for a server of the echo protocol."""
    if len(packet) < HEADERS or packet[0] != PLAIN or packet[9] != UDP or int.from_bytes(packet[2:4]) != len(packet):
        return False
    source, destination = int.from_bytes(packet[20:22]), int.from_bytes(packet[22:24])
    whole = not int.from_bytes(packet[6:8]) & FRAGMENT
    return whole and packet[16] < GROUPS and destination == ECHO and source != ECHO


class Server:
    """The circuit at work, which stands still between two packets."""

    def __init__(self, engine: str = 'model', speed: int | None = None) -> None:
        stream = Stream(echo(), engine=engine, speed=speed)
        self._behind = stream.behind
        self._packet = b''
        self._answers = stream.answers(self._signals())
        # Now it has started, and a window is open.
        next(self._answers)

    def _signals(self) -> Iterator[dict[str, bool]]:
        # As much silence as the first answer needs to come out.
        yield from ({} for _ in range(1 + self._behind))
        while True:
            number = int.from_bytes(self._packet, 'little')
            for bit in range(8 * len(self._packet)):
                yield {'A': bool(number >> bit & 1), 'Start': not bit}
            # And as much as the last bit needs. Only then the next packet is taken.
            yield from ({} for _ in range(LATE + self._behind))

    def reply(self, packet: bytes) -> bytes:
        """The reply to a packet for the port of echo, and nothing to any other one."""
        if not asks(packet):
            return b''
        self._packet = packet
        # The silence before the packet comes out first, and the reply begins later than the packet.
        deque(islice(self._answers, self._behind + LATE), maxlen=0)
        bits = islice(self._answers, 8 * len(packet))
        return sum(output['Y'] << place for place, output in enumerate(bits)).to_bytes(len(packet), 'little')

    def close(self) -> None:
        self._answers.close()


def note(reply: bytes, *_: object) -> None:
    print(f'{len(reply) - HEADERS} bytes back to {fields(reply)[1]}', file=sys.stderr, flush=True)


def serve(server: Server, address: str, port: int) -> None:
    """Answers what comes to the port, one packet after another. The next ones wait in the socket."""
    failures: list[GollyError] = []

    def answer(tunnel: Datagram, packet: bytes, peer: tuple[str, int]) -> None:
        try:
            if reply := server.reply(packet):
                tunnel.send(reply, peer, partial(note, reply))
        except GollyError as error:
            failures.append(error)
            Pyjo.IOLoop.singleton.stop()

    def failed(_: Datagram, error: object) -> None:
        print(f'server.py: {error}', file=sys.stderr, flush=True)

    with Datagram() as tunnel:
        tunnel.on('message', answer)
        tunnel.on('error', failed)
        tunnel.bind(address=address, port=port)
        print(f'waiting on {address}:{tunnel.port}', file=sys.stderr, flush=True)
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
            f'Usage: server.py [--engine <{"|".join(ENGINES)}>] [--speed <1 to 10>] [--listen [<address>:]<port>] [< a packet of IP]'
        )
    try:
        with closing(Server(opts.engine, opts.speed)) as server:
            if place:
                serve(server, place[1] or '127.0.0.1', int(place[2]))
            elif reply := server.reply(sys.stdin.buffer.read()):
                sys.stdout.buffer.write(reply)
                sys.stdout.buffer.flush()
                note(reply)
    except KeyboardInterrupt:
        pass
    except (GollyError, OSError, OverflowError, StreamError) as error:
        raise SystemExit(f'server.py: {error}') from None
