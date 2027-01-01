"""Letters of 3x5 cells for labels. They are conductors that touch nothing, so they stay as they are.

The font is 3x5 by Ryhon, https://ryhon.itch.io/3x5, under CC0. Only the backslash is changed, which
was the same as the slash.
"""

from __future__ import annotations

from .grid import CONDUCTOR, Grid

WIDTH, HEIGHT = 3, 5

# The characters of ASCII from the space on, 16 in a row.
GLYPHS = """\
... .#. #.# #.# .#. #.# ### .#. .#. .#. .#. ... ... ... ... ..#
... .#. #.# ### ### ..# #.# .#. #.. ..# ### .#. ... ... ... ..#
... .#. ... #.# #.. .#. .## ... #.. ..# .#. ### ... ### ... .#.
... ... ... ### ### #.. #.# ... #.. ..# ... .#. .#. ... ... #..
... .#. ... #.# .#. #.# ### ... .#. .#. ... ... #.. ... .#. #..

### .#. .#. ##. #.# ### ### ### ### ### ... ... ... ... ... ###
#.# ##. #.# ..# #.# #.. #.. ..# #.# #.# .#. .#. .## ### ##. ..#
#.# .#. ..# .#. ### ### ### .#. .#. ### ... ... #.. ... ..# .#.
#.# .#. .#. ..# ..# ..# #.# .#. #.# ..# .#. .#. .## ### ##. ...
### .#. ### ##. ..# ##. ### .#. ### ### ... #.. ... ... ... .#.

### ### ### ### ##. ### ### ### #.# .#. ..# #.# #.. #.# #.# ###
#.# #.# #.# #.. #.# #.. #.. #.. #.# ... ..# #.# #.. ### ### #.#
#.# ### ##. #.. #.# ##. ##. #.# ### .#. ..# ##. #.. #.# ### #.#
#.. #.# #.# #.. #.# #.. #.. #.# #.# .#. #.# #.# #.. #.# #.# #.#
### #.# ### ### ##. ### #.. ### #.# .#. ### #.# ### #.# #.# ###

### ### ### ### ### #.# #.# #.# #.# #.# ### ##. #.. .## .#. ...
#.# #.# #.# #.. .#. #.# #.# #.# #.# #.# ..# #.. #.. ..# #.# ...
### #.# ##. ### .#. #.# #.# #.# .#. .#. .#. #.. .#. ..# ... ...
#.. ### #.# ..# .#. #.# #.# ### #.# .#. #.. #.. ..# ..# ... ...
#.. ..# #.# ### .#. ### .#. #.# #.# .#. ### ##. ..# .## ... ###

#.. ... ... ... ... ... ... ... ... ... ... ... ... ... ... ...
.#. ### #.. ### ..# ### .## .## #.. .#. .#. #.. .#. #.# ##. ###
... ..# ### #.. ### ### .#. .## ### ... ... #.# .#. ### #.# #.#
... ### #.# #.. #.# #.. ### ##. #.# .#. .#. ##. .#. #.# #.# #.#
... ### ### ### ### ### .#. ##. #.# .#. ##. #.# ..# #.# #.# ###

... ... ... ... ... ... ... ... ... ... ... .#. .#. .#. ...
.## .## .## .## .#. #.# #.# #.# #.# .## ### .#. .#. .#. ...
.## .## .#. #.. .## #.# #.# #.# .#. .## .#. #.. ... ..# #.#
.#. ..# .#. ..# .#. #.# #.# ### #.# #.. #.. .#. .#. .#. .#.
.#. ..# .#. ##. .#. ### .#. #.# #.# #.. ### .#. .#. .#. ...
"""


def _load() -> dict[str, list[str]]:
    font: dict[str, list[str]] = {}
    for block in GLYPHS.split('\n\n'):
        for glyph in zip(*(line.split() for line in block.splitlines()), strict=True):
            font[chr(ord(' ') + len(font))] = list(glyph)
    return font


FONT = _load()


def write(text: str) -> Grid:
    """The cells of a text, which may have several lines, with the top left corner at (0, 0)."""
    unknown = sorted(set(text) - FONT.keys() - {'\n'})
    if unknown:
        raise ValueError(f'no letters for {" ".join(map(repr, unknown))}, only the ones of ASCII')
    return Grid(
        {
            (column * (WIDTH + 1) + x, row * (HEIGHT + 1) + y): CONDUCTOR
            for row, line in enumerate(text.split('\n'))
            for column, char in enumerate(line)
            for y, cells in enumerate(FONT[char])
            for x, cell in enumerate(cells)
            if cell == '#'
        }
    )


def picture(character: str) -> tuple[tuple[bool, ...], ...]:
    """The rows of a character, with a pixel for each cell of it."""
    cells = write(character)
    return tuple(tuple((x, y) in cells for x in range(WIDTH)) for y in range(HEIGHT))
