"""Pictures of patterns, in the colours of Golly."""

from __future__ import annotations

import struct
import zlib

from .grid import EMPTY, Grid

# Of the states 0 to 3, from Golly's WireWorld.rule, and of the lines between cells.
PALETTE = bytes((48, 48, 48, 0, 128, 255, 255, 255, 255, 255, 128, 0, 30, 30, 30))
LINE = 4


def to_png(grid: Grid, scale: int = 12) -> bytes:
    """Each cell is a square of scale pixels, with a margin of one cell around the pattern."""
    x0, y0, x1, y1 = grid.bounds()
    rows: list[bytes] = []
    for y in range(y0 - 1, y1 + 2):
        row = b'\0'  # no filter
        for x in range(x0 - 1, x1 + 2):
            row += bytes([grid.get((x, y), EMPTY)]) * (scale - 1) + bytes([LINE])
        rows += [row] * (scale - 1) + [b'\0' + bytes([LINE]) * (len(row) - 1)]

    def chunk(kind: bytes, data: bytes) -> bytes:
        checksum = struct.pack('>I', zlib.crc32(kind + data))
        return struct.pack('>I', len(data)) + kind + data + checksum

    # 8 bits per pixel, which is an index of the palette.
    header = struct.pack('>IIBBBBB', len(rows[0]) - 1, len(rows), 8, 3, 0, 0, 0)
    return b''.join(
        [
            b'\x89PNG\r\n\x1a\n',
            chunk(b'IHDR', header),
            chunk(b'PLTE', PALETTE),
            chunk(b'IDAT', zlib.compress(b''.join(rows), 9)),
            chunk(b'IEND', b''),
        ]
    )
