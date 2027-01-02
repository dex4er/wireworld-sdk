"""How the counters of a digital clock are joined: the pairs that go to 59, and the way of a carry over a colon.

Minutes and seconds are the same for a counter, so each pair of digits is made here. What comes after them may differ: hours that go to
23, or others.

Each carry has a small delay on its way. The displays look at their numbers every 96 generations, and a number must not change
just then. The delays move the changes of all the digits to the same point of this round.
"""

from dataclasses import dataclass

from counters import BITS, STEP, tens, units
from face import above, digit

from wirematrix import Circuit, Endpoint
from wirematrix.circuit import Part
from wirematrix.library import Cross, Delay

# From the tens to the units, as far as their displays are from each other.
PAIR = 192


@dataclass
class Sixty:
    """Two counters that go from 00 to 59 together."""

    units: Part
    tens: Part

    @property
    def digits(self) -> tuple[dict[int, Endpoint], dict[int, Endpoint]]:
        """The bits of the tens and of the units."""
        return digit(self.tens, 'B', (1, 2, 4)), digit(self.units, 'B', tuple(BITS))


def add_sixty(circuit: Circuit, place: int, number: int) -> Sixty:
    """The units count what comes to them, and the tens count the rounds of the units. The place is the one of the left display."""
    low, high = units(number % 10), tens(number // 10)
    ones = circuit.add(low, at=above(place + PAIR, low, 'B1'))
    decades = circuit.add(high, at=above(place, high, 'B1'))
    wait = circuit.add(Delay(9 * STEP), at=(place + 118, -178), orientation='r180')

    ones.C >> wait.A
    wait.Y >> decades.T
    return Sixty(ones, decades)


def add_crossing(
    circuit: Circuit, place: int, carry: Endpoint, light: Endpoint, periods: int
) -> tuple[Endpoint, Endpoint]:
    """The carry of the pair at this place goes on to the left, and the light of the colon goes down between them."""
    wait = circuit.add(Delay(periods * STEP), at=(place + 7, -136), orientation='r180')
    cross = circuit.add(Cross, at=(place - 22, -160), orientation='m0')

    light >> cross.A
    carry >> wait.A
    wait.Y >> cross.B
    return cross.Z, cross.Y
