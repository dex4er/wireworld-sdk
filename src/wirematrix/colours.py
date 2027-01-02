"""The colours of cells, in pictures and in Golly."""

from __future__ import annotations

import os
import re
from collections.abc import Iterator
from dataclasses import astuple, dataclass, fields, replace

type Colour = tuple[int, int, int]

# The basic ones of CSS.
WORDS: dict[str, Colour] = {
    'aqua': (0, 255, 255),
    'black': (0, 0, 0),
    'blue': (0, 0, 255),
    'fuchsia': (255, 0, 255),
    'gray': (128, 128, 128),
    'green': (0, 128, 0),
    'lime': (0, 255, 0),
    'maroon': (128, 0, 0),
    'navy': (0, 0, 128),
    'olive': (128, 128, 0),
    'orange': (255, 165, 0),
    'purple': (128, 0, 128),
    'red': (255, 0, 0),
    'silver': (192, 192, 192),
    'teal': (0, 128, 128),
    'white': (255, 255, 255),
    'yellow': (255, 255, 0),
}


@dataclass(frozen=True, slots=True)
class Colours:
    """Of the states 0 to 3, in their order, and of the lines between cells in a picture.

    Golly has a blue head and a white tail. Here the head is the brighter one, so a picture that stands still tells where an electron
    goes. It is light yellow, as the light of a bulb, and the blue of the tail is far from it and from the wire. The wires are darker
    than the ones of Golly, so that the electrons are easier to see.
    """

    empty: Colour = (48, 48, 48)
    head: Colour = (255, 244, 160)
    tail: Colour = (0, 128, 255)
    wire: Colour = (122, 70, 22)
    line: Colour = (30, 30, 30)

    def changed(self, text: str) -> Colours:
        """With others from a text, as head=white,tail=#0080ff."""
        names = [field.name for field in fields(self)]
        new: dict[str, Colour] = {}
        for part in filter(None, (part.strip() for part in text.split(','))):
            name, _, colour = (word.strip().lower() for word in part.partition('='))
            if name not in names:
                raise ValueError(f'colors are given as head=white,tail=#0080ff, for {", ".join(names)}, not as {part}')
            if re.fullmatch('#[0-9a-f]{6}', colour):
                red, green, blue = bytes.fromhex(colour[1:])
                new[name] = (red, green, blue)
            elif colour in WORDS:
                new[name] = WORDS[colour]
            else:
                raise ValueError(f'{name}: a color is #rrggbb or one of {", ".join(WORDS)}, not {colour or "nothing"}')
        return replace(self, **new)

    @classmethod
    def chosen(cls, text: str = '') -> Colours:
        """The usual ones, with what WIREMATRIX_COLORS says, and then with what the text does."""
        return cls().changed(os.environ.get('WIREMATRIX_COLORS', '')).changed(text)

    @property
    def palette(self) -> bytes:
        return bytes(value for colour in astuple(self) for value in colour)

    def rule(self) -> Iterator[str]:
        """The lines of a rule for Golly. It takes colours only together with the whole rule."""
        yield from RULE.strip().split('\n')
        for state, colour in enumerate((self.empty, self.head, self.tail, self.wire)):
            yield f'{state} {" ".join(map(str, colour))}'


# One or two heads around light a wire. Each variable has its own value, and a state that no line tells about stays.
RULE = """
@RULE WireWorld

The same as the WireWorld of Golly, with other colors.

@TABLE
n_states:4
neighborhood:Moore
symmetries:permute
var a={0,1,2,3}
var b=a
var c=a
var d=a
var e=a
var f=a
var g=a
var h=a
var i={0,2,3}
var j=i
var k=i
var l=i
var m=i
var n=i
var o=i
1,a,b,c,d,e,f,g,h,2
2,a,b,c,d,e,f,g,h,3
3,1,i,j,k,l,m,n,o,1
3,1,1,i,j,k,l,m,n,1

@COLORS
"""
