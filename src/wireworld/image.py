"""Pictures and animations of patterns, in the colours of Golly but with darker wires."""

from __future__ import annotations

import struct
import zlib
from collections.abc import Iterable, Iterator

from .grid import EMPTY, Grid

# Of the states 0 to 3, from Golly's WireWorld.rule, and of the lines between cells. Only the wires are darker than
# the (255, 128, 0) of Golly, so that the electrons are easier to see.
PALETTE = bytes((48, 48, 48, 0, 128, 255, 255, 255, 255, 154, 90, 30, 30, 30, 30))
LINE = 4
# What is the same as in the picture before.
SAME = 5
# Pixels of a cell from which there are lines. In a smaller one they would take too much of it.
LINES_FROM = 6
# The time of a picture of an animation, in hundredths of a second.
FRAME = 5


def to_png(grid: Grid, scale: int = 12) -> bytes:
    """Each cell is a square of scale pixels, with a margin of one cell around the pattern."""
    rows = picture(grid, scale)

    def chunk(kind: bytes, data: bytes) -> bytes:
        checksum = struct.pack('>I', zlib.crc32(kind + data))
        return struct.pack('>I', len(data)) + kind + data + checksum

    # 8 bits per pixel, which is an index of the palette.
    header = struct.pack('>IIBBBBB', len(rows[0]), len(rows), 8, 3, 0, 0, 0)
    return b''.join(
        [
            b'\x89PNG\r\n\x1a\n',
            chunk(b'IHDR', header),
            chunk(b'PLTE', PALETTE),
            # Each row starts with the number of its filter, which is none.
            chunk(b'IDAT', zlib.compress(b''.join(b'\0' + row for row in rows), 9)),
            chunk(b'IEND', b''),
        ]
    )


def to_gif(grids: Iterable[Grid], scale: int = 4) -> Iterator[bytes]:
    """The parts of an animation that goes on for ever, of the states of one pattern."""
    before: Grid | None = None
    x0 = y0 = 0
    for grid in grids:
        if before is None:
            x0, y0, _, _ = grid.bounds()
            rows = picture(grid, scale)
            # A palette of 8 colours, and the extension that makes it start again.
            yield b'GIF89a' + struct.pack('<HHBBB', len(rows[0]), len(rows), 0b11110010, 0, 0)
            yield PALETTE.ljust(3 * 8, b'\0') + b'\x21\xff\x0bNETSCAPE2.0\x03\x01\0\0\0'
            left = top = 0
        else:
            # Only the part with changes, and in it only the cells that are different.
            changed = Grid({at: state for at, state in grid.items() if before[at] != state})
            x, y, _, _ = changed.bounds()
            rows = squares(changed, changed.bounds(), scale, SAME, SAME) if changed else [bytes([SAME])]
            left, top = ((x - x0 + 1) * scale, (y - y0 + 1) * scale) if changed else (0, 0)
        # The picture stays when the next one comes, and SAME is transparent.
        yield b'\x21\xf9\x04' + struct.pack('<BHBB', 0b101, FRAME, SAME, 0)
        yield b'\x2c' + struct.pack('<HHHHB', left, top, len(rows[0]), len(rows), 0)
        yield b'\x03' + blocks(lzw(b''.join(rows), 3))
        before = grid
    yield b'\x3b'


def picture(grid: Grid, scale: int) -> list[bytes]:
    """The rows of pixels of a pattern with a margin of one cell."""
    x0, y0, x1, y1 = grid.bounds()
    return squares(grid, (x0 - 1, y0 - 1, x1 + 1, y1 + 1), scale, EMPTY, LINE)


def squares(grid: Grid, bounds: tuple[int, int, int, int], scale: int, empty: int, line: int) -> list[bytes]:
    x0, y0, x1, y1 = bounds
    lines = 1 if scale >= LINES_FROM else 0
    rows: list[bytes] = []
    for y in range(y0, y1 + 1):
        row = b''.join(
            bytes([grid.get((x, y), empty)]) * (scale - lines) + bytes([line]) * lines for x in range(x0, x1 + 1)
        )
        rows += [row] * (scale - lines) + [bytes([line]) * len(row)] * lines
    return rows


def lzw(data: bytes, depth: int) -> bytes:
    """The compression of GIF, for pixels of so many bits.

    The table has each string that is a longer one without its end. So the longest one that comes next is found by
    halving, and not pixel by pixel, which matters as there are millions of them, most in long runs of the same.
    """
    clear, end = 1 << depth, (1 << depth) + 1
    table, size = {bytes([i]): i for i in range(clear)}, depth + 1
    out = bytearray()
    buffer = clear
    filled = size
    at, total = 0, len(data)
    while at < total:
        rest = total - at
        known, unknown = 1, 2
        while unknown <= rest and data[at : at + unknown] in table:
            known, unknown = unknown, 2 * unknown
        unknown = min(unknown, rest + 1)
        while unknown - known > 1:
            middle = (known + unknown) // 2
            if data[at : at + middle] in table:
                known = middle
            else:
                unknown = middle
        buffer |= table[data[at : at + known]] << filled
        filled += size
        # The codes of clear and end have no strings, but they count. There are no longer codes than 12 bits, and a
        # full table is kept, as the rest of a picture is much like its beginning.
        number = len(table) + 2
        if known < rest and number < 1 << 12:
            table[data[at : at + known + 1]] = number
            if number == 1 << size:
                size += 1
        at += known
        whole = filled // 8
        out += (buffer & (1 << 8 * whole) - 1).to_bytes(whole, 'little')
        buffer >>= 8 * whole
        filled -= 8 * whole
    buffer |= end << filled
    return bytes(out + buffer.to_bytes((filled + size + 7) // 8, 'little'))


def blocks(data: bytes) -> bytes:
    """In parts of up to 255 bytes, each with its length before it, and an empty one at the end."""
    parts = (data[i : i + 255] for i in range(0, len(data), 255))
    return b''.join(bytes([len(part)]) + part for part in parts) + b'\0'
