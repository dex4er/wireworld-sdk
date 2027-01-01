"""A server that gives back whatever one sends to it: a packet comes again and again, and each time it leaves with its addresses swapped.

              source           destination      data
    packet    10.7.0.1:40000   10.7.0.2:7       Hello
    reply     10.7.0.2:7       10.7.0.1:40000   Hello

This is the echo protocol, and 7 is its port. It is the simplest server that there can be, and good to find out whether packets come through a network in both directions.

The circuit that answers is in swap.py, with the explanation how it works. server.py connects it to a real network.

How it is built in WireWorld:

- The packet goes around in a loop, as many cells long as all its bits need. They leave one after another, byte by byte, and in each byte the lowest bit first.

- The loop below has the same length and a single electron. It marks where a packet begins, which the bits themselves do not tell.

- The circuit swaps whole words, and never looks at what is in them. So the order of the bits within a word does not matter, as long as it is the same in both words.

- The next packet may begin while the last bits of the reply are still on their way. Each bit meets only what came as many periods before it as a shift register holds, so two packets in the circuit do not disturb each other.
"""

import sys
from ipaddress import IPv4Address

from Pyjo.GetOpt import GetOpt
from swap import LATE, STEP, echo

from wireworld import Circuit
from wireworld.library import Memory

UDP = 17
# The echo protocol has a port of its own.
ECHO = 7
CLIENT, SERVER = ('10.7.0.1', 40000), ('10.7.0.2', ECHO)
DATA = 'Hello'
# Both headers together, and the data that the loops have room for.
HEADERS, MOST = 28, 8
PLACES = 8 * (HEADERS + MOST)
ROUND = PLACES * STEP


def checksum(content: bytes) -> int:
    """The sum of the words, where the carry comes back at the lowest bit, turned over."""
    total = sum(int.from_bytes(content[place : place + 2].ljust(2, b'\0')) for place in range(0, len(content), 2))
    while total > 0xFFFF:
        total = (total & 0xFFFF) + (total >> 16)
    return total ^ 0xFFFF


def packet(source: tuple[str, int], destination: tuple[str, int], data: bytes) -> bytes:
    """A packet of IP with a datagram of UDP inside, as a computer sends it."""
    addresses = IPv4Address(source[0]).packed + IPv4Address(destination[0]).packed
    size = (len(data) + 8).to_bytes(2)
    ports = source[1].to_bytes(2) + destination[1].to_bytes(2) + size
    # The checksum of UDP covers the addresses too. 0 would mean that there is none.
    inner = checksum(addresses + bytes([0, UDP]) + size + ports + data) or 0xFFFF
    # Version 4 and a header of 5 words, the length, no number and no fragments, 64 routers at most on the way.
    begin = bytes([0x45, 0]) + (len(data) + HEADERS).to_bytes(2) + bytes([0, 0, 0, 0, 64, UDP])
    return begin + checksum(begin + addresses).to_bytes(2) + addresses + ports + inner.to_bytes(2) + data


def udp_echo(name: str, content: bytes) -> Circuit:
    """The packet in a loop, a loop with a signal for its first bit, and the circuit that answers."""
    circuit = Circuit(name, period=STEP)
    sent = circuit.add(Memory(int.from_bytes(content, 'little'), PLACES, STEP), at=(-68, -30))
    first = circuit.add(Memory(1, PLACES, STEP), at=(-68, 54))
    answer = circuit.add(echo(), at=(0, 0))
    end = circuit.add_output('Reply', at=(147, 26))

    sent.Q >> answer.A
    first.Q >> answer.Start
    answer.Y >> end

    circuit.add_label('PACKET', at=(-68, 45), of=sent)
    circuit.add_label('START', at=(-68, 129), of=first)
    circuit.add_label('ADDRESSES', at=(30, -8))
    circuit.add_label('PORTS', at=(90, -8))
    circuit.add_label('REPLY', at=(127, 19), of=end)
    return circuit


def reply(circuit: Circuit, size: int) -> bytes:
    """The packet that comes out in the second round."""
    start = ROUND + LATE * STEP + circuit.element.variants[0].delay['Reply']
    simulation = circuit.simulate()
    simulation.run(start + ROUND)
    signals = simulation.history['Reply']
    return sum((start + bit * STEP in signals) << bit for bit in range(8 * size)).to_bytes(size, 'little')


def fields(content: bytes) -> list[str]:
    """Both addresses with their ports, and the data."""
    places = [
        f'{IPv4Address(content[12 + 4 * n : 16 + 4 * n])}:{int.from_bytes(content[20 + 2 * n : 22 + 2 * n])}'
        for n in (0, 1)
    ]
    return [*places, content[HEADERS:].decode(errors='replace')]


circuit = udp_echo('UdpEcho', packet(CLIENT, SERVER, DATA.encode()))

if __name__ == '__main__':
    opts = GetOpt().option('client=s', default='{}:{}'.format(*CLIENT)).option('data=s', default=DATA).parse()
    try:
        address, _, port = opts.client.partition(':') if opts and not sys.argv[1:] else ('', '', '')
        content = packet((address, int(port)), SERVER, opts.data.encode()) if opts else b''
    except (ValueError, OverflowError):
        content = b''
    if not HEADERS <= len(content) <= HEADERS + MOST:
        raise SystemExit(f'Usage: circuit.py [--client <address>:<port>] [--data <at most {MOST} bytes>]')

    circuit = udp_echo('UdpEcho', content)
    print(f'{"":8}{"source":23}{"destination":23}data')
    for name, found in (('packet', content), ('reply', reply(circuit, len(content)))):
        source, destination, data = fields(found)
        print(f'{name:8}{source:23}{destination:23}{data}')
