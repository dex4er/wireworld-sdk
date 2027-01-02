from collections.abc import Iterable

from wirematrix.element import Element

from .memory import Memory

# The places of a byte.
BYTE = 8


class BitSequence(Memory):
    """Always the same bits on Q, one after another, and then again from the first one.

    BitSequence(11, bits=5, period=6) gives 1, 1, 0, 1, 0, a bit every 6 generations, from the lowest one. The bits can also be
    given as

        b'Hi'                     bytes, one after another, each from its lowest bit
        [1, 0, 0, 1]              the bits themselves
        [8, 12, 10], width=4      numbers that take so many places each, from the lowest bit

    When there are less of them than bits, the rest of the round is silent.

    It is what a circuit gets its data from, when nobody is there to send any: the numbers for an adder, the orders for a memory, or a
    packet from a network. Laboratories have a device for the same work, the pattern generator, which plays a row of bits over and over
    again into a circuit that is tested.

    In WireWorld it is a Memory that nobody writes, so the gates are left out, and a loop of wire is all that remains. There an
    electron is a 1 and an empty place is a 0, so the bits can be seen in the picture, and a change of the data moves no
    wire. It has to go around for ever, as a wire can keep a bit only while it moves. What should come only once needs a loop that is
    longer than anybody will wait.

    Two of them with the same number of places stay together for ever. So a second one can tell what the bits of the first one mean, for
    example with a single 1 where a number begins. A Clock with the time of a round and with the same pace does this too.
    """

    # It is known by its shape in a flowchart: there a parallelogram is what goes into a program or comes out of it.
    figure = 'lean-r'

    def __init__(
        self,
        data: int | Iterable[int],
        bits: int,
        period: int,
        tap: int | None = None,
        width: int | None = None,
    ) -> None:
        super().__init__(data if isinstance(data, int) else joined(data, width), bits, period, tap)
        self.element = Element('BitSequence', self.element.variants)


def joined(numbers: Iterable[int], width: int | None) -> int:
    """All the numbers in one, the first one at the lowest places."""
    if width is None:
        width = BYTE if isinstance(numbers, bytes | bytearray) else 1
    total = 0
    for place, number in enumerate(numbers):
        if not 0 <= number < 1 << width:
            raise ValueError(f'{number} does not fit into {width} bits')
        total |= number << place * width
    return total
