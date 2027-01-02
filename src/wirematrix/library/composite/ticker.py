from collections.abc import Sequence
from dataclasses import replace
from functools import cache, partial
from itertools import count

from wirematrix.circuit import Circuit, Composite, Part
from wirematrix.element import Element, Input, Output
from wirematrix.font import picture
from wirematrix.hardware import Hardware, flip_flops, literal, together
from wirematrix.library.basic import Delay

from .pixels import FUNNEL, LIGHTS, ORDER, Table, check_characters, columns_of, glyph, lines, screen
from .rom import PLACES, lookup, table
from .tower import TOWERS, pairs

# From the input to the output, in cells.
WIDTH = 160
# A tick has whole rounds of the memory in both periods. In a shorter one a character is never complete, and for a longer one there is no room.
ROUNDS = 192
SHORTEST, LONGEST = 576, 1920
# Where the parts of a letter are, when the pulse goes down at 0, and where it comes in.
LETTERS = {
    4: (replace(TOWERS[4], top=8, middle=2), 79),
    6: (replace(TOWERS[6], top=8, middle=2, left=(-26, 'm0'), right=(6, 'r0')), 80),
}


def waiting(tick: int) -> Delay:
    """The wire that makes a whole tick together with the straight way through the display."""
    return next(
        delay
        for generations in count(tick - WIDTH)
        if generations - (delay := Delay(generations)).size[0] + 1 == tick - WIDTH
    )


def moment(
    tick: int,
    period: int,
    address: Sequence[str],
    columns: Sequence[tuple[str, int]],
    start: int,
    turns: dict[str, int],
) -> tuple[Circuit, dict[str, Part]]:
    """The memory of a Rom without the stages of its address: the word is the one that passes when the pulse comes."""
    tower, right = LETTERS[period]
    circuit = Circuit(f'MomentFor{period}', period=period)
    pulse = circuit.add_input(address[0], at=(right, 0), facing='E')
    wire = waiting(tick)
    # Its ends are in the lowest row but one.
    wait = circuit.add(wire, at=(-8 - wire.size[0], 2 - wire.size[1]), orientation='m0')
    pulse >> wait.A
    wait.Y >> circuit.add_output('Y', at=(right - WIDTH, 0), facing='W')
    return circuit, pairs(circuit, period, tower, pulse, columns, turns)


def ticker_display(period: int, characters: str, tick: int) -> Circuit:
    """The memory with the wire for the next display at the top, and the pixels below it."""
    circuit = Circuit(f'TickerDisplayFor{period}', period=period)
    columns = columns_of(characters)
    outputs = [name for name, _ in columns]
    build = partial(lookup, period, ['A'], columns, partial(moment, tick))
    shape = Composite(build, turn=PLACES).variant(['A'], [*outputs, 'Y'])
    memory = circuit.add(Table(Element('CharacterMemory', [shape])), at=(0, 0))
    circuit.add_input('A', at=memory.A.at, facing='E') >> memory.A
    memory.Y >> circuit.add_output('Y', at=memory.Y.at, facing='W')

    signals = {name: memory.ports[name] for name in outputs}
    top = memory.ports[outputs[0]].at[1] + FUNNEL
    screen(circuit, signals, top, doublers=16 if period == 6 else None)
    return circuit


class TickerDisplay:
    """One place of a moving text. It shows a character, and gives it to the next display at the left a tick later.

    In a row of them a text that comes in at the right end runs to the left, as the news on the front of a building or the next stop in
    a bus. Such a sign is a shift register: each place takes over what its neighbour had, all at the same moment. With numbers of 4 bits this would
    be 4 flip-flops for each place and a clock for all of them, and the wires of the bits would cross the one of the clock.

    Here there is a single wire, and no number on it at all. A character is a moment. TickerDisplay('ABCD') looks at its input in rounds
    of 16 periods, which begin in the generation 0. A signal in the first period of a round is an A, in the next one a B, and so on:

        period    0  1  2  3  4  ...  15
        A         1  .  .  .  .  ...  .
        B         .  1  .  .  .  ...  .
        C         .  .  1  .  .  ...  .

    Engineers call it pulse-position modulation, and radio-controlled models get the position of each lever in this way. In WireWorld it is
    especially cheap. The shapes of the characters go around in loops of wire, and the memory of a CharacterDisplay has to make a moment from the
    number first, to look when the right one passes. Here the signal is that moment, so it goes straight to the loops. What it finds
    stays in flip-flops, so one signal in a tick is enough. A space needs one as well, or the old character stays.

    What keeps the character for the next display is only a folded wire. It is exactly so long that the way from A to Y takes one tick,
    768 generations or another multiple of 192, from 576 to 1920. These are whole rounds for signals every 4 generations and every 6, so
    the moment means the same in each display.

    A is at the right edge and Y at the left one, 160 cells from each other in the same row. So displays placed every 160 cells touch
    each other with their ports, and there is no wire between them that would take time.
    """

    A: Input
    Y: Output

    def __init__(self, characters: str, tick: int = 768) -> None:
        check_characters(characters)
        if tick % ROUNDS or not SHORTEST <= tick <= LONGEST:
            raise ValueError(f'a tick is a multiple of {ROUNDS} from {SHORTEST} to {LONGEST}, not {tick}')
        self.characters = characters
        self.tick = tick
        self.constant = len(ORDER) * len(characters)
        # The number of the character that stays, although it comes as a moment.
        self.capacity = lines(characters)
        self.element = ticker_element(characters, tick)
        self.shows = picture(' ')
        # The period of a round. A tick has whole rounds, so it does not matter that the display works before the generation 0 too.
        self.place = 0

    @property
    def verilog(self) -> Hardware:
        size = (PLACES - 1).bit_length()
        pictures = [glyph(picture(character)) for character in self.characters]
        lines = f"""
            reg [{size - 1}:0] place;
            reg [{len(LIGHTS) - 1}:0] kept;
            wire [{len(LIGHTS) - 1}:0] found;
            wire [{len(LIGHTS) - 1}:0] now = A ? found : kept;
            assign Y = A;
            assign {together(LIGHTS)} = now;
        """
        found = table('place', size, 'found', len(LIGHTS), pictures)
        states = flip_flops('place', f'place + {literal(1, size)}', 'PLACE') + flip_flops('kept', 'now')
        return Hardware(
            [lines, found, states],
            {'PLACE': literal(self.place, size), 'START': literal(glyph(self.shows), len(LIGHTS))},
        )

    def logic(self) -> None:
        self.Y = self.A
        if self.A:
            self.shows = picture(self.characters[self.place] if self.place < len(self.characters) else ' ')
        self.place = (self.place + 1) % PLACES


@cache
def ticker_element(characters: str, tick: int) -> Element:
    """The shapes for 4 and for 6."""
    shapes = [Composite(partial(ticker_display, period, characters, tick), turn=PLACES) for period in (4, 6)]
    return Element('TickerDisplay', [shape.variant(['A'], ['Y']) for shape in shapes])
