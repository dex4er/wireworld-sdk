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
from functools import partial

import Pyjo.IOLoop
from circuit import ECHO, HEADERS, UDP, fields
from Pyjo.GetOpt import GetOpt
from Pyjo.IOLoop.Datagram import Datagram
from swap import LATE, echo

from wirematrix import SerialPort
from wirematrix.golly import GollyError
from wirematrix.stream import StreamError

ENGINES = ['model', 'wireworld', 'bgolly', 'golly']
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


def reply(port: SerialPort, packet: bytes) -> bytes:
    """The reply to a packet for the port of echo, and nothing to any other one."""
    return port.send(packet) if asks(packet) else b''


def note(answer: bytes, *_: object) -> None:
    print(f'{len(answer) - HEADERS} bytes back to {fields(answer)[1]}', file=sys.stderr, flush=True)


def serve(port: SerialPort, address: str, number: int) -> None:
    """Answers what comes to the port, one packet after another. The next ones wait in the socket."""
    failures: list[GollyError] = []

    def answer(tunnel: Datagram, packet: bytes, peer: tuple[str, int]) -> None:
        try:
            if found := reply(port, packet):
                tunnel.send(found, peer, partial(note, found))
        except GollyError as error:
            failures.append(error)
            Pyjo.IOLoop.singleton.stop()

    def failed(_: Datagram, error: object) -> None:
        print(f'server.py: {error}', file=sys.stderr, flush=True)

    with Datagram() as tunnel:
        tunnel.on('message', answer)
        tunnel.on('error', failed)
        tunnel.bind(address=address, port=number)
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
        with SerialPort(echo(), late=LATE, engine=opts.engine, speed=opts.speed) as port:
            if place:
                serve(port, place[1] or '127.0.0.1', int(place[2]))
            elif found := reply(port, sys.stdin.buffer.read()):
                sys.stdout.buffer.write(found)
                sys.stdout.buffer.flush()
                note(found)
    except KeyboardInterrupt:
        pass
    except (GollyError, OSError, OverflowError, StreamError) as error:
        raise SystemExit(f'server.py: {error}') from None
