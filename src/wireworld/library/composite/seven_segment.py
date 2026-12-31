from wireworld.circuit import Circuit, Composite, Endpoint
from wireworld.element import Input, Output
from wireworld.library.basic import Bar, Doubler, FlipFlopD, Memory, Or, Shift, Xor

from .gates import And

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
# From one table to the next one, in cells, and so in generations.
APART = 24


def late_for_4(weight: int) -> Circuit:
    """The pulse P goes on to Y, and it comes so many periods later when there is a signal on B."""
    circuit = Circuit(f'Late{weight}', period=4)
    pulse = circuit.add_input('P', at=(-1, 2))
    bit = circuit.add_input('B', at=(13, -2), facing='N')
    long = circuit.add(And, at=(0, 0), orientation='m270', variant=1)
    short = circuit.add(Xor, at=(6, 51), orientation='m180', variant=1)
    wait = circuit.add(Shift(weight, 4), at=(12, 42), orientation='m270')
    either = circuit.add(Or, at=(19, 59))

    pulse >> long.A
    bit >> long.B
    pulse >> short.A
    long.Y >> short.B
    long.Y >> wait.A
    wait.Y >> either.A
    short.Y >> either.B
    either.Y >> circuit.add_output('Y', at=(24, 61))
    return circuit


def late_for_6(weight: int) -> Circuit:
    """The same with small gates."""
    circuit = Circuit(f'Late{weight}', period=6)
    pulse = circuit.add_input('P', at=(-1, 14))
    bit = circuit.add_input('B', at=(5, -2), facing='N')
    long = circuit.add(And, at=(0, 0), orientation='m90', variant=0)
    short = circuit.add(Xor, at=(14, 10), orientation='m180', variant=0)
    wait = circuit.add(Shift(weight, 6), at=(20, 0), orientation='m180')
    either = circuit.add(Or, at=(28, 12))

    pulse >> long.A
    bit >> long.B
    pulse >> short.A
    long.Y >> short.B
    long.Y >> wait.A
    wait.Y >> either.A
    short.Y >> either.B
    either.Y >> circuit.add_output('Y', at=(33, 14))
    return circuit


def table(letter: str, turn: int) -> int:
    """The column of a bar, with a bit for each digit, turned by so many of them."""
    return sum(1 << (int(digit, DIGITS) + turn) % DIGITS for digit in LIT[letter])


def column_for_4(letter: str, turn: int) -> Circuit:
    """Q is on after a pulse on C when the digit that is just passing in the table lights this bar."""
    circuit = Circuit(f'Column{letter}', period=4)
    pulse = circuit.add_input('C', at=(-3, -2), facing='N')
    kept = circuit.add(FlipFlopD, at=(0, 0), orientation='r180', variant=0)
    column = circuit.add(Memory(table(letter, turn), DIGITS, 4), at=(-5, 19), orientation='r180')

    column.Q >> kept.D
    pulse >> kept.C
    kept.Q >> circuit.add_output('Q', at=(-5, 28), facing='S')
    return circuit


def column_for_6(letter: str, turn: int) -> Circuit:
    """The same with a table of longer rows."""
    circuit = Circuit(f'Column{letter}', period=6)
    pulse = circuit.add_input('C', at=(-3, -3), facing='N')
    kept = circuit.add(FlipFlopD, at=(0, 0), orientation='m270', variant=1)
    column = circuit.add(Memory(table(letter, turn), DIGITS, 6), at=(-6, 7), orientation='m180')

    column.Q >> kept.D
    pulse >> kept.C
    kept.Q >> circuit.add_output('Q', at=(11, 26), facing='S')
    return circuit


# The pulse starts first periods late, and the tables are turned so that it finds the number that is on the inputs. Both shapes
# have to be at the same moment of the round when they begin, as logic() is one for both.
def decoder_for_4(first: int = 11, turn: int = 12) -> Circuit:
    circuit = Circuit('SevenSegmentDecoderFor4', period=4)
    start = circuit.add(Memory(1 << first, DIGITS, 4), at=(-32, -2))
    pulse = start.Q
    for bit in range(BITS):
        stage = circuit.add(late_for_4(2**bit), at=(bit * 29, 0))
        circuit.add_input(f'B{2**bit}', at=(bit * 29 + 14, -36), facing='N') >> stage.B
        pulse >> stage.P
        pulse = stage.Y

    for number, letter in enumerate(reversed(ORDER)):
        x = (len(ORDER) - 1 - number) * APART
        column = circuit.add(column_for_4(letter, turn + number * APART // 4), at=(x - 51, 78))
        pulse >> column.C
        column.Q >> circuit.add_output(letter, at=(x - 51, 110), facing='S')
    return circuit


def decoder_for_6(first: int = 2, turn: int = 1) -> Circuit:
    circuit = Circuit('SevenSegmentDecoderFor6', period=6)
    start = circuit.add(Memory(1 << first, DIGITS, 6), at=(-24, 0))
    pulse = start.Q
    for bit in range(BITS):
        stage = circuit.add(late_for_6(2**bit), at=(bit * 39, 0))
        circuit.add_input(f'B{2**bit}', at=(bit * 39 + 5, -34), facing='N') >> stage.B
        pulse >> stage.P
        pulse = stage.Y

    for number, letter in enumerate(reversed(ORDER)):
        x = (len(ORDER) - 1 - number) * APART
        column = circuit.add(column_for_6(letter, turn + number * APART // 6), at=(x - 11, 24))
        pulse >> column.C
        column.Q >> circuit.add_output(letter, at=(x + 6, 56), facing='S')
    return circuit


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
    write the table into a memory that is only read, a ROM, and to look up the number there. Such a memory with the shapes
    of letters was the character generator of old terminals. Here each bar has its own column of the table.

        start --> 1 --> 2 --> 4 --> 8 --> table A, flip-flop --> A
                  |     |     |     |  +-> table B, flip-flop --> B
                  B1    B2    B4    B8 +-> ...

    In WireWorld the table turns. A memory of wire has no addresses: the 16 bits of each column go around in a loop, one in
    each period, and all that one can choose is the moment to look. So the number is made into time. A pulse starts once in a
    round, when the 0 passes, and goes through four stages. In each of them there are two ways. When the bit is 0, it takes
    the short one. When it is 1, it takes the long one, which has 1, 2, 4 or 8 periods more. For a 13, which is 8 + 4 + 1,
    these are 13 periods together, so the pulse comes just when the 13 passes. The first computers with mercury tubes or
    magnetic drums waited for their data in the same way.

    What is found has to stay until the next round, so a D flip-flop takes the bit when the pulse comes. As long as it keeps
    a 1, a signal comes out in each period. The bits of the number have to be there all the time as well, as from flip-flops.
    A number that changes in the first half of a round, while the pulse is still in the stages, may give a wrong digit
    until the next pulse, as some stages see the old number and some the new one. In the second half it is always safe.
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

    shapes = [
        # In a stage an And opens the long way, and an Xor closes the short one at the same moment, as two signals cancel each
        # other there. No wires cross in it. The pulse goes through the stages from the left to the right, and then back along
        # the tables. It needs 24 generations from one table to the next, and in this time they turn by 6 bits. So each of
        # them starts turned by 6 bits more than the one before it, and the pulse finds the same digit in all of them. The
        # folded wires at the top make the higher bits wait until the pulse has come to their stages.
        Composite(decoder_for_4, turn=DIGITS),
        # The same with small gates. Here the tables turn by 4 bits from one to the next.
        Composite(decoder_for_6, turn=DIGITS),
    ]

    def __init__(self) -> None:
        # The digit that passes in the tables.
        self.passing = 0
        # The pulses that wait in each stage, for as many periods as the bit is worth.
        self.waiting = [[False] * 2**bit for bit in range(BITS)]
        self.shown = 0

    def logic(self) -> None:
        for letter, digits in LIT.items():
            setattr(self, letter, f'{self.shown:X}' in digits)
        pulse = self.passing == 0
        for on, stage in zip((self.B1, self.B2, self.B4, self.B8), self.waiting, strict=True):
            stage.append(pulse and on)
            pulse = stage.pop(0) or (pulse and not on)
        if pulse:
            self.shown = self.passing
        self.passing = (self.passing + 1) % DIGITS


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

    shapes = [
        # A signal every 4 generations is bright enough for the bars, as a quarter of their cells are heads.
        Composite(display_for_4, turn=DIGITS),
        # Signals 6 generations apart leave most of a wire dark. So there is a Doubler behind each output of the decoder, a
        # small ring, and a third of the cells of a lit bar are heads. This is all that a wire can hold.
        Composite(display_for_6, turn=DIGITS),
    ]

    def logic(self) -> None:
        """Nothing comes out of it."""
