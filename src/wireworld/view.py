"""What lamps and displays show, as text for the terminal."""

from __future__ import annotations

import re
from collections.abc import Mapping

from .entity import Shows

LIT, DARK = '●', '○'
# Two characters for a pixel, as they are about twice as high as wide.
PIXEL, EMPTY = '██', '··'


def write_shows(time: int, shows: Mapping[str, Shows]) -> str:
    """A line with the generation, the lights and the digits, and pictures side by side below it."""
    groups: dict[str, list[str]] = {}
    pictures: list[tuple[tuple[bool, ...], ...]] = []
    for name, value in shows.items():
        if isinstance(value, tuple):
            pictures.append(value)
            continue
        # The ones without a label are only numbered.
        groups.setdefault(re.sub(r'-\d+$', '', name), []).append(
            value if isinstance(value, str) else LIT if value else DARK
        )
    line = ', '.join(f'{name} {" ".join(values)}' for name, values in groups.items())
    rows = [
        ' ' * 10 + '   '.join(''.join(PIXEL if on else EMPTY for on in row) for row in side)
        for side in zip(*pictures, strict=True)
    ]
    return '\n'.join([f'{time:>8}  {line}'.rstrip(), *rows])
