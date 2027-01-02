from functools import partial

from wirematrix.circuit import Circuit, Composite, Endpoint
from wirematrix.element import Input, Output
from wirematrix.hardware import Hardware, together
from wirematrix.library.basic import Bar, Doubler

from .rom import PLACES, Search, lookup, table

BITS = 4
DIGITS = 2**BITS
# The digits for which each bar is lit.
LIT = {
    'A': '02356789ACEF',
    'B': '01234789AD',
    'C': '013456789ABD',
    'D': '0235689BCDE',
    'E': '0268ABCDEF',
    'F': '045689ABCEF',
    'G': '2345689ABDEF',
}
# The bars from the left to the right, as their wires go down without crossing. The pulse comes from the right.
ORDER = 'DEGFABC'
# The place of each bar on the display, and how it is turned.
BARS = {
    'A': (11, 0, 'r180'),
    'B': (47, 12, 'r90'),
    'C': (47, 59, 'r90'),
    'D': (12, 94, 'r0'),
    'E': (0, 59, 'r90'),
    'F': (0, 12, 'r90'),
    'G': (12, 47, 'r0'),
}
# For each bar, from the left to the right, a number with a 1 for each digit that lights it.
COLUMNS = [(letter, sum(1 << int(digit, DIGITS) for digit in LIT[letter])) for letter in ORDER]
# The bars of each digit, from A as the lowest bit.
WORDS = [sum((f'{digit:X}' in LIT[letter]) << bit for bit, letter in enumerate(LIT)) for digit in range(DIGITS)]
ADDRESS = [f'B{2**bit}' for bit in range(BITS)]


class SevenSegmentDecoder:
    """Tells which of the seven bars of a display have to be lit for the number on B8, B4, B2 and B1, from 0 to F.

    A computer keeps a number as bits, and people want to see a digit. A display of seven bars is enough for that, as in a
    calculator, a clock or a lift, and a decoder stands between the bits and the bars:

              A              A  B  C  D  E  F  G
            -----         0  #  #  #  #  #  #  .
         F |     | B      1  .  #  #  .  .  .  .
           |  G  |        2  #  #  .  #  #  .  #
            -----         3  #  #  #  #  .  .  #
         E |     | C      4  .  #  #  .  .  #  #
           |     |        ...
            -----         E  #  .  .  #  #  #  #
              D           F  #  .  .  .  #  #  #

    It can be made of gates, some for each bar, and then their wires cross each other in many places. The other way is to
    look the number up in a table. Such a memory with the shapes of letters was the character generator of old terminals.
    This one is a Rom with a word of 7 bits for each of the 16 digits, and it works in the same way: the table goes around in loops
    of wire, and a pulse looks into them at the right moment, every 16 periods.

    The bits of the number have to be there all the time, as from flip-flops. A number that changes in the first half of a round
    of the loops may give a wrong digit until the next one, and in the second half it is always safe.
    """

    B1: Input
    B2: Input
    B4: Input
    B8: Input
    A: Output
    B: Output
    C: Output
    D: Output
    E: Output
    F: Output
    G: Output

    constant = len(LIT) * DIGITS

    shapes = [
        # The large one, for signals that follow fast.
        Composite(partial(lookup, 4, ADDRESS, COLUMNS), turn=PLACES),
        # The same with small gates.
        Composite(partial(lookup, 6, ADDRESS, COLUMNS), turn=PLACES),
    ]

    def __init__(self) -> None:
        self.search = Search(BITS)

    @property
    def verilog(self) -> Hardware:
        return self.search.hardware(ADDRESS, [*LIT], WORDS)

    def logic(self) -> None:
        shown = self.search.step((self.B1, self.B2, self.B4, self.B8))
        for letter, digits in LIT.items():
            setattr(self, letter, f'{shown:X}' in digits)


def display(period: int, variant: int) -> Circuit:
    """The decoder at the top, and the digit below it."""
    circuit = Circuit(f'SevenSegmentFor{period}', period=period)
    decoder = circuit.add(SevenSegmentDecoder, at=(0, 0), variant=variant)
    for bit in range(BITS):
        port = decoder.ports[f'B{2**bit}']
        circuit.add_input(f'B{2**bit}', at=(port.at[0], -period), facing='N') >> port

    signals: dict[str, Endpoint] = {}
    for letter in ORDER:
        signals[letter] = decoder.ports[letter]
        if period == 6:
            x, y = signals[letter].at
            brighter = circuit.add(Doubler, at=(x, y + 3), orientation='r90')
            signals[letter] >> brighter.A
            signals[letter] = brighter.Y

    left, top = signals['D'].at
    for letter in 'FGEDABC':
        x, y, turned = BARS[letter]
        bar = circuit.add(Bar(40, 8), at=(left + 44 + x, top + 5 + y), orientation=turned)
        signals[letter] >> bar.A
        circuit.name_light(bar, letter)
    return circuit


def display_for_4() -> Circuit:
    return display(4, variant=0)


def display_for_6() -> Circuit:
    return display(6, variant=1)


class SevenSegment:
    """Shows the number on B8, B4, B2 and B1 as a digit, from 0 to 9 and then from A to F.

    It is a SevenSegmentDecoder with a Bar for each of its outputs. There is nothing to tell it when to look: the decoder
    does it by itself, every 16 periods. Without signals it shows a 0, as this is the number without any bits.

    Not all the bars change at once. The decoder looks up one bar after another, and the light needs time to run through a
    bar and to leave it. So the digit has to stand still for some hundreds of generations, or nobody can read it.

    Nothing comes out of it, as of a lamp at the end of a wire.
    """

    B1: Input
    B2: Input
    B4: Input
    B8: Input

    shows = '0'
    constant = SevenSegmentDecoder.constant

    shapes = [
        # A signal every 4 generations is bright enough for the bars, as a quarter of their cells are heads.
        Composite(display_for_4, turn=PLACES),
        # Signals 6 generations apart leave most of a wire dark. So there is a Doubler behind each output of the decoder, a
        # small ring, and a third of the cells of a lit bar are heads. This is all that a wire can hold.
        Composite(display_for_6, turn=PLACES),
    ]

    verilog = table(together(ADDRESS), BITS, together(f'light_{letter}' for letter in LIT), len(LIT), WORDS)

    def logic(self) -> None:
        self.shows = f'{self.B1 + 2 * self.B2 + 4 * self.B4 + 8 * self.B8:X}'
