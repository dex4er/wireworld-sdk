from collections.abc import Mapping
from functools import cache, partial

from wireworld.circuit import Circuit, Composite, Endpoint
from wireworld.element import Element, Input
from wireworld.font import WIDTH, write
from wireworld.library.basic import Doubler, Pixel

from .rom import PLACES, lookup

# The rows of wire in a half of a pixel, and the distance between two pixels, with room for two wires between them.
ROWS = 8
APART = 38
# The free rows above the pixels, where the wires come together.
FUNNEL = 60
# Where the wires of the pixels come from, from the left to the right, so that none of them cross. Each one is a column and a row. The
# pixels at the sides get theirs from the outside, the lowest one from the farthest wire. The ones in the middle get them through
# the gaps, two in each, and the ones at the top from above.
ORDER = [
    *((0, row) for row in (4, 3, 2, 1, 0)),
    *((1, row) for row in (4, 2, 0, 1, 3)),
    *((2, row) for row in (0, 1, 2, 3, 4)),
]


def pin(column: int, row: int) -> str:
    """The name of the input of a pixel, in the order in which we read."""
    return f'D{row * WIDTH + column}'


def screen(circuit: Circuit, signals: Mapping[str, Endpoint], left: int, top: int, doubled: bool) -> None:
    """The pixels, with the signals that come from above in their order."""
    for column, row in ORDER:
        signal = signals[pin(column, row)]
        if doubled:
            x, y = signal.at
            brighter = circuit.add(Doubler, at=(x, y + 3), orientation='r90')
            signal >> brighter.A
            signal = brighter.Y
        from_left = column == 0 or (column == 1 and row % 2 == 0)
        turned = 'r90' if row == 0 else 'r0' if from_left else 'm0'
        pixel = circuit.add(Pixel(ROWS), at=(left + column * APART, top + row * APART), orientation=turned)
        signal >> pixel.A


def pixel_display(doubled: bool) -> Circuit:
    circuit = Circuit('PixelDisplayFor6' if doubled else 'PixelDisplayForFast', period=6 if doubled else None)
    # With some other distances the wires do not get through.
    apart = 14
    signals = {
        pin(*place): circuit.add_input(pin(*place), at=(number * apart, 0), facing='N')
        for number, place in enumerate(ORDER)
    }
    middle = (len(ORDER) - 1) * apart // 2
    screen(circuit, signals, middle - APART - 2 * ROWS, FUNNEL, doubled)
    return circuit


class PixelDisplay:
    """A piece of a screen, 3 pixels wide and 5 pixels high. Each input lights one of them, as long as signals come.

    The inputs are in the order in which we read, from the top left to the bottom right:

        D0  D1  D2
        D3  D4  D5
        D6  D7  D8
        D9  D10 D11
        D12 D13 D14

    This is about the smallest size in which all the letters can still be told from each other. Real displays of single characters mostly
    have 5 x 7. Unlike the bars of a SevenSegment, pixels can show any picture. The price is one bit for each of them, 15 and not 7, and it
    grows with the picture: a screen of 320 x 200 needs 64000.

    In a flat world the way to the pixels in the middle is closed by the ones around them, and their wires have to get between these. There
    are four such pixels and two gaps, so two wires go through each. The wire that is closer to the middle ends first, so none of them cross, but the
    inputs are not in the order of their numbers at the top.
    """

    D0: Input
    D1: Input
    D2: Input
    D3: Input
    D4: Input
    D5: Input
    D6: Input
    D7: Input
    D8: Input
    D9: Input
    D10: Input
    D11: Input
    D12: Input
    D13: Input
    D14: Input

    shapes = [
        # Signals 6 generations apart leave most of a wire dark. So there is a Doubler for each input, and a third of the cells of a lit
        # pixel are heads. This is all that a wire can hold.
        Composite(partial(pixel_display, True)),
        # For signals that follow faster. They are bright enough alone.
        Composite(partial(pixel_display, False)),
    ]

    def logic(self) -> None:
        """Nothing comes out of it."""


def character_display(period: int, characters: str) -> Circuit:
    """The memory with the shapes of the characters at the top, and the pixels below it."""
    circuit = Circuit(f'CharacterDisplayFor{period}', period=period)
    shapes = [write(character) for character in characters]
    columns = [(pin(*place), sum((place in shape) << number for number, shape in enumerate(shapes))) for place in ORDER]
    address = [f'B{2**bit}' for bit in range(lines(characters))]
    outputs = [name for name, _ in columns]
    turns = Composite(partial(lookup, period, address, columns), turn=PLACES)
    memory = circuit.add(Table(Element('CharacterMemory', [turns.variant(address, outputs)])), at=(0, 0))
    for name in address:
        port = memory.ports[name]
        circuit.add_input(name, at=(port.at[0], -period), facing='N') >> port

    signals = {name: memory.ports[name] for name in outputs}
    first, last = (memory.ports[outputs[end]].at for end in (0, -1))
    left = (first[0] + last[0]) // 2 - APART - 2 * ROWS
    screen(circuit, signals, left, first[1] + FUNNEL, doubled=period == 6)
    return circuit


class Table:
    """The memory inside. The display has no outputs, so nobody asks for the logic of it."""

    def __init__(self, element: Element) -> None:
        self.element = element

    def logic(self) -> None:
        """Only the cells of it are used."""


def lines(characters: str) -> int:
    return (len(characters) - 1).bit_length()


class CharacterDisplay:
    """Shows one of the given characters, the one whose number is on B8, B4, B2 and B1.

    CharacterDisplay('0123456789ABCDEF') shows the number itself, as a SevenSegment does. But the characters can be any 2 to 16 ones
    of ASCII, in any order, as '+-*/=' or the letters of a word. For 2 of them there is only B1, and for 3 or 4 also B2.

    It is a PixelDisplay below a memory with the shapes of the characters, as a Rom with words of 15 bits. Such a memory was a chip
    of its own in terminals and home computers, the character generator. The computer kept only the number of each letter on the
    screen, one byte, and the shape was looked up again and again while the picture was drawn.

    There is nothing to tell it when to look: it does that by itself, every 16 periods. Without signals it shows the first character. A
    number that does not have one gives an empty display.

    Not all the pixels change at once. The memory looks up one after another, and the light needs time to fill a pixel and to
    leave it. So a character has to stand still for some hundreds of generations, or nobody can read it.

    Nothing comes out of it, as of a lamp at the end of a wire.
    """

    def __init__(self, characters: str) -> None:
        if not 2 <= len(characters) <= PLACES:
            raise ValueError(f'there can be 2 to {PLACES} characters, not {len(characters)}')
        self.characters = characters
        self.element = characters_element(characters)

    def logic(self) -> None:
        """Nothing comes out of it."""


@cache
def characters_element(characters: str) -> Element:
    """The shapes for 4 and for 6."""
    address = [f'B{2**bit}' for bit in range(lines(characters))]
    shapes = [Composite(partial(character_display, period, characters), turn=PLACES) for period in (4, 6)]
    return Element('CharacterDisplay', [shape.variant(address, []) for shape in shapes])
