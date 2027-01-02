import random
import re
import struct
import zlib
from typing import Any

from Pyjo.File import tempdir
from Pyjo.Test import *

from wirematrix import HEAD, TAIL, Circuit, Grid, render_entity
from wirematrix.colours import Colours
from wirematrix.image import FRAME, LINES_FROM, SAME, lzw, picture, to_gif, to_png
from wirematrix.library import Clock, Xor


def unpacked(data: bytes, depth: int) -> bytes:
    """The pixels from the compression of GIF, read as a browser does it."""
    clear, end = 1 << depth, (1 << depth) + 1
    bits = int.from_bytes(data, 'little')
    table: list[bytes] = []
    size = depth + 1
    out: list[bytes] = []
    last = b''
    while True:
        code = bits & (1 << size) - 1
        bits >>= size
        if code == end:
            return b''.join(out)
        if code == clear:
            table = [bytes([i]) for i in range(clear)] + [b'', b'']
            size, last = depth + 1, b''
            continue
        text = table[code] if code < len(table) else last + last[:1]
        if last and len(table) < 1 << 12:
            table.append(last + text[:1])
            if len(table) == 1 << size and size < 12:
                size += 1
        out.append(text)
        last = text


def pictures(gif: bytes) -> tuple[list[list[bytes]], set[int]]:
    """The rows of pixels of each picture of an animation, as they are seen, and the times between them."""
    width, height = struct.unpack('<HH', gif[6:10])
    at = 13 + 3 * 8
    screen = [bytearray(width) for _ in range(height)]
    found: list[list[bytes]] = []
    times: set[int] = set()

    def data() -> bytes:
        nonlocal at
        parts: list[bytes] = []
        while gif[at]:
            parts.append(gif[at + 1 : at + 1 + gif[at]])
            at += gif[at] + 1
        at += 1
        return b''.join(parts)

    while gif[at] != 0x3B:
        if gif[at] == 0x21:
            kind = gif[at + 1]
            at += 2
            block = data()
            if kind == 0xF9:
                times.add(struct.unpack('<H', block[1:3])[0])
            continue
        left, top, wide, high = struct.unpack('<HHHH', gif[at + 1 : at + 9])
        depth = gif[at + 10]
        at += 11
        pixels = unpacked(data(), depth)
        assert len(pixels) == wide * high
        for number, pixel in enumerate(pixels):
            if pixel != SAME:
                screen[top + number // wide][left + number % wide] = pixel
        found.append([bytes(row) for row in screen])
    return found, times


circuit = Circuit('Wires')
gate = circuit.add(Xor)
circuit.add_input('A') >> gate.A
circuit.add_input('B') >> gate.B
gate.Y >> circuit.add_output('Y')
circuit.input['A'] = True

with subtest('Compression'):
    rng = random.Random(5)
    for name, data in (
        ('nothing', b''),
        ('one pixel', b'\x03'),
        ('a long run', b'\x05' * 100_000),
        ('a pattern', b'\x00\x01\x02\x03\x03\x03' * 2000),
        ('noise, for more than a full table', bytes(rng.randrange(8) for _ in range(40_000))),
        ('runs', b''.join(bytes([rng.randrange(8)]) * rng.randrange(1, 90) for _ in range(4000))),
    ):
        ok(unpacked(lzw(data, 3), 3) == data, name)
    ok(len(lzw(b'\x05' * 100_000, 3)) < 1000, 'a long run gets short')

with subtest('Pictures'):
    grid = Grid({(3, 5): HEAD, (4, 5): TAIL})
    is_deeply_ok(picture(grid, 1), [bytes(4), bytes([0, HEAD, TAIL, 0]), bytes(4)], 'a margin of one cell')
    for scale in (LINES_FROM - 1, LINES_FROM):
        rows = picture(grid, scale)
        is_deeply_ok([len(rows), len(rows[0])], [3 * scale, 4 * scale], f'a scale of {scale}')
        is_ok(4 in rows[0], scale == LINES_FROM, 'lines between cells only in large ones')
    png = to_png(grid, 7)
    is_deeply_ok(struct.unpack('>II', png[16:24]), (28, 21), 'the size of a picture')
    start = png.index(b'IDAT') + 4
    raw = zlib.decompress(png[start : start + struct.unpack('>I', png[start - 8 : start - 4])[0]])
    ok(raw == b''.join(b'\0' + row for row in picture(grid, 7)), 'and its pixels')

with subtest('Animation'):
    for scale in (1, 4, 8):
        grids = [Clock(7).element.variants[0].cells.run(time) for time in range(9)]
        # The same state twice in a row has nothing to draw.
        grids.insert(4, grids[3])
        gif = b''.join(to_gif(grids, scale))
        found, times = pictures(gif)
        ok(found == [picture(grid, scale) for grid in grids], f'each picture with the scale {scale}')
        is_deeply_ok(times, {FRAME}, 'the time between them')
        ok(gif[13:].startswith(Colours().palette), 'the colours')
        other = Colours(wire=(1, 2, 3))
        ok(b''.join(to_gif(grids, scale, other))[13:].startswith(other.palette), 'and others')

with subtest('Files'), tempdir() as directory:
    target = directory.child('wires.gif')
    delay = circuit.element.variants[0].delay['Y']
    render_entity(circuit, target)
    found, _ = pictures(target.slurp())
    is_ok(len(found), max(24, delay) + 1, 'until a signal has got through')
    render_entity(circuit, target, generations=3, until=10, step=2, scale=5)
    some, _ = pictures(target.slurp())
    is_ok(len(some), 4, 'the generations 3, 5, 7 and 9')
    is_ok(len(some[0]), len(found[0]) // 4 * 5, 'the size of a cell')
    options: dict[str, Any]
    for options, message in (
        ({'generations': 3, 'until': 2}, 'cannot end in 2'),
        ({'step': 0}, 'at least 1'),
        ({'scale': 0}, 'at least 1'),
    ):
        throws_ok(lambda: render_entity(circuit, target, **options), re.compile(message), message)
    throws_ok(
        lambda: render_entity(circuit, directory.child('wires.png'), until=5), re.compile('only an animation'), 'png'
    )
    throws_ok(lambda: render_entity(circuit, directory.child('wires.rle'), scale=5), re.compile('only a pict'), 'rle')

done_testing()
