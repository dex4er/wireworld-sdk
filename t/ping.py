import random
import signal
import socket
import subprocess
import sys

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import SerialPort
from wirematrix.golly import find_bgolly
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'network', 'ping')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE.child('circuit.py'))
live = load_module(EXAMPLE.child('pong.py'))
icmp = module.icmp
command = [sys.executable, str(EXAMPLE.child('pong.py'))]

# The only checksums whose carry comes back at the lowest bit. All the higher bits of a word are 1, and its bytes are swapped.
AROUND = [int.from_bytes(word.to_bytes(2, 'little')) for word in range(0xFFF8, 0xFFFF)]


def sequence_for(checksum: int, identifier: int) -> int:
    """The number that gives this checksum to a request without data."""
    return ((checksum ^ 0xFFFF) - 0x0800 - identifier) % 0xFFFF


def opened(engine: str) -> SerialPort:
    return SerialPort(live.echo(), late=live.WORD, engine=engine)


def answer(message: bytes, engine: str = 'model') -> bytes:
    with opened(engine) as port:
        return live.reply(port, message)


with subtest('example/network/ping/circuit.py'):
    is_ok(module.checksum(bytes.fromhex('0001f203f4f5f6f7')), 0x220D, 'the checksum of the example in RFC 1071')
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('circuit.py'))], ['Ping'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the cells in {name}')
        check_entity(live.echo, engine=engine)
        pass_ok(f'the cells of the nested circuit in {name}')
    for identifier, sequence in ((module.IDENTIFIER, module.SEQUENCE), (0xFEFE, 1), (0, 0)):
        circuit = module.ping('Ping', icmp(8, identifier, sequence))
        is_ok(module.reply(circuit), icmp(0, identifier, sequence), f'{identifier:04x} {sequence:04x}')
    # A sum of this kind has two ways to write 0, and the one who checks it takes both.
    other = module.reply(module.ping('Ping', icmp(8, 0xFFFF, 0xFFFF)))
    is_ok(other.hex(), '0000ffffffffffff', 'the other 0')
    is_ok(module.checksum(other), 0, 'which is right as well')

with subtest('example/network/ping/pong.py'):
    chance = random.Random(1)
    sizes = [0, 1, 2, 56, 57, 1400]
    for engine in ('model', 'wireworld', 'bgolly'):
        if engine == 'bgolly' and engine not in engines:
            continue
        for size in sizes[:4] if engine == 'wireworld' else sizes:
            rest = (chance.randrange(1 << 16), chance.randrange(1 << 16), chance.randbytes(size))
            is_ok(answer(icmp(8, *rest), engine), icmp(0, *rest), f'{size} bytes of data in {engine}')
        for checksum in AROUND:
            rest = (0x1234, sequence_for(checksum, 0x1234))
            request = icmp(8, *rest)
            is_ok(request[2:4].hex(), f'{checksum:04x}', 'the checksum')
            is_ok(answer(request, engine), icmp(0, *rest), f'the carry comes back in {engine}')
    for name, message in (('a reply', icmp(0, 1, 1)), ('another type', icmp(13, 1, 1)), ('too short', b'\x08\0\0')):
        is_ok(answer(message), b'', f'nothing for {name}')
    several = [(chance.randrange(1 << 16), number, chance.randbytes(number % 5)) for number in range(12)]
    messages = [message for rest in several for message in (icmp(8, *rest), icmp(0, *rest))]
    for engine in ('model', *(name for name in engines if name == 'bgolly')):
        with opened(engine) as port:
            found = [live.reply(port, message) for message in messages]
        is_deeply_ok(
            found, [reply for rest in several for reply in (icmp(0, *rest), b'')], f'a row of them in {engine}'
        )


with subtest('As a filter'):
    done = subprocess.run(command, input=icmp(8, 0x1234, 1, b'\r\n\xff'), capture_output=True)
    is_ok(done.stdout, icmp(0, 0x1234, 1, b'\r\n\xff'), 'bytes come and go as they are')
    is_ok(done.stderr.decode().strip(), '11 bytes, number 1', 'and a note')
    done = subprocess.run(command, input=b'', capture_output=True)
    is_deeply_ok([done.stdout, done.returncode], [b'', 0], 'nothing for nothing')

with subtest('On a port'):
    server = subprocess.Popen([*command, '--listen', '0'], stderr=subprocess.PIPE, text=True)
    assert server.stderr
    waiting = server.stderr.readline()
    like_ok(waiting, r'^waiting on 127\.0\.0\.1:\d+$', 'the address')
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(10)
        client.connect(('127.0.0.1', int(waiting.rpartition(':')[2])))
        client.send(icmp(0, 7, 1))
        client.send(b'')
        for number in range(3):
            client.send(icmp(8, 7, number, b'abc'))
        is_deeply_ok(
            [client.recv(100) for _ in range(3)], [icmp(0, 7, number, b'abc') for number in range(3)], 'replies'
        )
    server.send_signal(signal.SIGINT)
    is_ok(
        server.communicate(timeout=10)[1],
        ''.join(f'11 bytes, number {number}\n' for number in range(3)),
        'notes, and no error',
    )
    is_ok(server.returncode, 0, 'Ctrl+C is the end')

done_testing()
