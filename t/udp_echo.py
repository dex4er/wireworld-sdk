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

EXAMPLE = curfile().dirname().sibling('example', 'network', 'udp-echo')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE.child('circuit.py'))
live = load_module(EXAMPLE.child('server.py'))
swap = load_module(EXAMPLE.child('swap.py'))
packet, checksum = module.packet, module.checksum
CLIENT, SERVER = module.CLIENT, module.SERVER
command = [sys.executable, str(EXAMPLE.child('server.py'))]


def address(chance: random.Random, port: int | None = None) -> tuple[str, int]:
    """Any address of a single computer, with the port or with any but the one of echo."""
    numbers = [chance.randrange(1, 224), *(chance.randrange(256) for _ in range(3))]
    return '.'.join(map(str, numbers)), chance.randrange(1024, 1 << 16) if port is None else port


def changed(content: bytes, place: int, value: bytes) -> bytes:
    return content[:place] + value + content[place + len(value) :]


with subtest('example/network/udp-echo/circuit.py'):
    hello = packet(CLIENT, SERVER, b'Hello')
    is_ok(checksum(hello[:20]), 0, 'the checksum of IP')
    pseudo = hello[12:20] + bytes([0, 17]) + hello[24:26]
    is_ok(checksum(pseudo + hello[20:]), 0, 'the checksum of UDP')
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('circuit.py'))], ['UdpEcho'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the cells in {name}')
        check_entity(swap.echo, engine=engine)
        pass_ok(f'the cells of the nested circuit in {name}')
    chance = random.Random(2)
    for data in (b'', b'Hello', b'\xff' * 8, chance.randbytes(8)):
        source, destination = address(chance), address(chance)
        circuit = module.udp_echo('UdpEcho', packet(source, destination, data))
        is_ok(module.reply(circuit, 28 + len(data)), packet(destination, source, data), f'{len(data)} bytes of data')

with subtest('example/network/udp-echo/server.py'):
    chance = random.Random(1)
    sizes = [0, 1, 2, 31, 200, 1472]
    for engine in ('model', 'wireworld', 'bgolly'):
        if engine == 'bgolly' and engine not in engines:
            continue
        pairs = [
            (address(chance), address(chance, 7), chance.randbytes(size))
            for size in sizes[: 3 if engine == 'wireworld' else 6]
        ]
        # All the bits that change their places, and none of them.
        pairs += [(('0.0.0.0', 0), ('223.255.255.255', 7), b''), (('10.0.0.7', 1031), ('10.0.0.7', 7), b'\xff\xff')]
        with SerialPort(live.echo(), late=live.LATE, engine=engine) as port:
            for source, destination, data in pairs:
                request = packet(source, destination, data)
                is_ok(
                    live.reply(port, request),
                    packet(destination, source, data),
                    f'{len(data)} bytes of data in {engine}',
                )
                is_ok(live.reply(port, changed(request, 9, b'\1')), b'', 'and nothing for another protocol')

with subtest('What gets no answer'):
    hello = packet(CLIENT, SERVER, b'Hello')
    ok(live.asks(hello), 'a packet for the port of echo does')
    ok(live.asks(changed(hello, 6, b'\x40\0')), 'also one that must not be cut into fragments')
    for name, content in (
        ('nothing', b''),
        ('IPv6', changed(hello, 0, b'\x60')),
        ('a header with options', changed(hello, 0, b'\x46')),
        ('a wrong length', hello + b'\0'),
        ('the first fragment', changed(hello, 6, b'\x20\0')),
        ('the last fragment', changed(hello, 6, b'\0\1')),
        ('another port', packet(CLIENT, (SERVER[0], 9), b'Hello')),
        ('another server of echo', packet((CLIENT[0], 7), SERVER, b'Hello')),
        ('a group', packet(CLIENT, ('224.0.0.1', 7), b'Hello')),
        ('everybody', packet(CLIENT, ('255.255.255.255', 7), b'Hello')),
    ):
        ok(not live.asks(content), name)

with subtest('As a filter'):
    done = subprocess.run(command, input=packet(CLIENT, SERVER, b'\r\n\xff'), capture_output=True)
    is_ok(done.stdout, packet(SERVER, CLIENT, b'\r\n\xff'), 'bytes come and go as they are')
    is_ok(done.stderr.decode().strip(), '3 bytes back to 10.7.0.1:40000', 'and a note')
    done = subprocess.run(command, input=b'', capture_output=True)
    is_deeply_ok([done.stdout, done.returncode], [b'', 0], 'nothing for nothing')

with subtest('On a port'):
    process = subprocess.Popen([*command, '--listen', '0'], stderr=subprocess.PIPE, text=True)
    assert process.stderr
    waiting = process.stderr.readline()
    like_ok(waiting, r'^waiting on 127\.0\.0\.1:\d+$', 'the address')
    texts = [b'one', b'two', b'three']
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(10)
        client.connect(('127.0.0.1', int(waiting.rpartition(':')[2])))
        client.send(packet(SERVER, CLIENT, b'a reply'))
        client.send(b'')
        for text in texts:
            client.send(packet(CLIENT, SERVER, text))
        is_deeply_ok([client.recv(100) for _ in texts], [packet(SERVER, CLIENT, text) for text in texts], 'replies')
    process.send_signal(signal.SIGINT)
    is_ok(
        process.communicate(timeout=10)[1],
        ''.join(f'{len(text)} bytes back to 10.7.0.1:40000\n' for text in texts),
        'notes, and no error',
    )
    is_ok(process.returncode, 0, 'Ctrl+C is the end')

done_testing()
