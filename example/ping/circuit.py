"""A computer that somebody pings: a request comes again and again, and each time the reply leaves.

    request   08 00  e5 ca  12 34  00 01
    reply     00 00  ed ca  12 34  00 01
              type   sum    who    number

Ping finds out whether another computer is there, and how long the way to it takes. It sends a message of ICMP, the protocol that networks use to talk about themselves, and the other side has to send it back. The
identifier tells which program has asked, and the number which of its requests it was, so both have to come back as they were. Real ones have some data behind them, and here there is none.

The circuit that answers is in echo.py, with the explanation how it works. pong.py connects it to a real network.

How it is built in WireWorld:

- The request goes around in a loop, as many cells long as all its bits need. They leave one after another, byte by byte, and in each byte the lowest bit first. This is the order that Ethernet has for them too.

- The loop below has the same length and a single electron. It marks where a message begins, which the bits themselves do not tell.

- The words of a message have their higher byte first, so in this order the two bytes of a word are swapped. It does not matter for the checksum: when the carry comes back at the bottom, the sum of swapped words is the
  swapped sum.
"""

import sys

from echo import STEP, WORD, echo
from Pyjo.GetOpt import GetOpt

from wireworld import Circuit
from wireworld.library import Memory

# The shortest message has no data, only these four words.
WORDS = 4
# Silence between two requests.
PAUSE = 8
PLACES = WORDS * WORD + PAUSE
ROUND = PLACES * STEP
REQUEST, REPLY = 8, 0
IDENTIFIER, SEQUENCE = 0x1234, 1


def checksum(message: bytes) -> int:
    """The sum of the words, where the carry comes back at the lowest bit, turned over."""
    total = sum(int.from_bytes(message[place : place + 2].ljust(2, b'\0')) for place in range(0, len(message), 2))
    while total > 0xFFFF:
        total = (total & 0xFFFF) + (total >> 16)
    return total ^ 0xFFFF


def icmp(kind: int, identifier: int, sequence: int, data: bytes = b'') -> bytes:
    """A message as ping sends it."""
    rest = identifier.to_bytes(2) + sequence.to_bytes(2) + data
    return bytes([kind, 0]) + checksum(bytes([kind, 0, 0, 0]) + rest).to_bytes(2) + rest


def ping(name: str, message: bytes) -> Circuit:
    """The message in a loop, a loop with a signal for its first bit, and the circuit that answers."""
    circuit = Circuit(name, period=STEP)
    request = circuit.add(Memory(int.from_bytes(message, 'little'), PLACES, STEP), at=(-36, 0))
    first = circuit.add(Memory(1, PLACES, STEP), at=(-36, 46))
    answer = circuit.add(echo(), at=(0, -6))
    end = circuit.add_output('Reply', at=(96, 2))

    request.Q >> answer.A
    first.Q >> answer.Start
    answer.Y >> end

    circuit.add_label('REQUEST', at=(-36, 39), of=request)
    circuit.add_label('START', at=(-36, 84), of=first)
    circuit.add_label('ECHO', at=(56, 69), of=answer)
    circuit.add_label('REPLY', end)
    return circuit


def reply(circuit: Circuit) -> bytes:
    """The message that comes out in the second round."""
    delay = circuit.element.variants[0].delay['Reply']
    simulation = circuit.simulate()
    simulation.run(2 * ROUND + WORD * STEP + delay)
    start = ROUND + WORD * STEP + delay
    bits = WORDS * WORD
    number = sum((start + bit * STEP in simulation.history['Reply']) << bit for bit in range(bits))
    return number.to_bytes(bits // 8, 'little')


circuit = ping('Ping', icmp(REQUEST, IDENTIFIER, SEQUENCE))

if __name__ == '__main__':
    opts = GetOpt().option('identifier=s', default=hex(IDENTIFIER)).option('sequence=s', default=str(SEQUENCE)).parse()
    try:
        numbers = [int(text, 0) for text in (opts.identifier, opts.sequence)] if opts and not sys.argv[1:] else []
    except ValueError:
        numbers = []
    if not numbers or not all(0 <= number <= 0xFFFF for number in numbers):
        raise SystemExit('Usage: circuit.py [--identifier <0 to 0xffff>] [--sequence <0 to 0xffff>]')

    identifier, sequence = numbers
    message = icmp(REQUEST, identifier, sequence)
    circuit = ping('Ping', message)
    print('          type checksum identifier sequence')
    for name, sent in (('request', message), ('reply', reply(circuit))):
        print(f'{name:8}  {sent[:2].hex()} {sent[2:4].hex()}     {sent[4:6].hex()}       {sent[6:8].hex()}')
