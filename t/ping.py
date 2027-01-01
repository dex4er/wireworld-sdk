import random
import subprocess
import sys

from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld.golly import find_bgolly
from wireworld.project import load_circuits, load_module
from wireworld.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'ping')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
module = load_module(EXAMPLE.child('circuit.py'))
live = load_module(EXAMPLE.child('pong.py'))
icmp = module.icmp

# The only checksums whose carry comes back at the lowest bit. All the higher bits of a word are 1, and its bytes are swapped.
AROUND = [int.from_bytes(word.to_bytes(2, 'little')) for word in range(0xFFF8, 0xFFFF)]


def sequence_for(checksum: int, identifier: int) -> int:
    """The number that gives this checksum to a request without data."""
    return ((checksum ^ 0xFFFF) - 0x0800 - identifier) % 0xFFFF


with subtest('example/ping/circuit.py'):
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
    answer = module.reply(module.ping('Ping', icmp(8, 0xFFFF, 0xFFFF)))
    is_ok(answer.hex(), '0000ffffffffffff', 'the other 0')
    is_ok(module.checksum(answer), 0, 'which is right as well')

with subtest('example/ping/pong.py'):
    chance = random.Random(1)
    sizes = [0, 1, 2, 56, 57, 1400]
    for engine in ('model', 'python', 'bgolly'):
        if engine == 'bgolly' and engine not in engines:
            continue
        for size in sizes[:4] if engine == 'python' else sizes:
            rest = (chance.randrange(1 << 16), chance.randrange(1 << 16), chance.randbytes(size))
            is_ok(live.answer(icmp(8, *rest), engine), icmp(0, *rest), f'{size} bytes of data in {engine}')
        for checksum in AROUND:
            rest = (0x1234, sequence_for(checksum, 0x1234))
            request = icmp(8, *rest)
            is_ok(request[2:4].hex(), f'{checksum:04x}', 'the checksum')
            is_ok(live.answer(request, engine), icmp(0, *rest), f'the carry comes back in {engine}')
    for name, message in (('a reply', icmp(0, 1, 1)), ('another type', icmp(13, 1, 1)), ('too short', b'\x08\0\0')):
        is_ok(live.answer(message), b'', f'nothing for {name}')

with subtest('As a filter'):
    command = [sys.executable, str(EXAMPLE.child('pong.py'))]
    done = subprocess.run(command, input=icmp(8, 0x1234, 1, b'\r\n\xff'), capture_output=True)
    is_ok(done.stdout, icmp(0, 0x1234, 1, b'\r\n\xff'), 'bytes come and go as they are')
    is_ok(done.stderr.decode().strip(), '11 bytes to somebody, number 1', 'and a note')
    done = subprocess.run(command, input=b'', capture_output=True)
    is_deeply_ok([done.stdout, done.returncode], [b'', 0], 'nothing for nothing')

done_testing()
