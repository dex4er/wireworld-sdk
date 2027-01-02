"""The cells of WireWorld again, as ready-made parts that fit to each other on all sides.

A wire of five cells can be laid out by hand, and a junction too. A gate has many more cells, wires that part, and two loops that
share a side. So this is done here as chips are made: each kind of cell is laid out once, with its pins at the edges, and then only the
places of the cells and the wires between them are left. inverter.py does that.

There are three kinds, which differ only in how they count the heads around:

- PLAIN has two neighbours, as in cell.py, so "one or two heads" is an OR gate.
- JUNCTION has three, as in junction.py, so it is "not all of them are equal".
- TWINS has four, but two of them always do the same, and one circuit stands for both. So their head counts twice. It lights the cell when
  it comes alone, and with any other head it makes three, which is too many. Without it any of the others is enough. This is
  an exclusive or: (A or B) xor the twins.

The pins go in pairs: on side 1 the cell hears its neighbour on In1, and tells it about its own head on Out1. A cell with a side 3 has a
crossing inside, where the news for this neighbour goes over the wire that comes from side 2.
"""

from dataclasses import dataclass

from wirematrix import Circuit
from wirematrix.circuit import Part
from wirematrix.entity import Model
from wirematrix.library import Cross, Lamp, Nimply, NotAllEqual, Or, Shift, Xor

PERIOD = 6
# A head comes back to its own gate after so many generations, and once more after twice as many. The cells of cell.py are faster, with
# 78. But with wires to a side 3 and with long ways around the corners there has to be more time.
ROUND = 102


@dataclass(frozen=True)
class Kind:
    """The places of the parts, which were found by trying many at random, and the periods of both delays."""

    parts: dict[str, tuple[int, int, str]]
    pins: dict[str, tuple[int, int, str]]
    once: int
    twice: int


PLAIN = Kind(
    parts={
        'near': (-5, 0, 'r90'),
        'gate': (0, 12, 'r90'),
        'once': (-21, 5, 'r0'),
        'twice': (-25, 19, 'r90'),
        'busy': (-6, 10, 'r0'),
        'lamp': (-11, 21, 'r180'),
    },
    pins={'In1': (-30, 8, 'W'), 'In2': (5, 8, 'E'), 'Out1': (-30, 32, 'W'), 'Out2': (5, 32, 'E')},
    once=10,
    twice=3,
)

JUNCTION = Kind(
    parts={
        'near': (-11, -2, 'r90'),
        'gate': (-1, 11, 'r90'),
        'once': (-28, 3, 'r270'),
        'twice': (-28, 17, 'm0'),
        'busy': (-13, 7, 'r180'),
        'lamp': (4, 19, 'm270'),
        'above': (6, 8, 'm180'),
        'cross': (6, -8, 'r180'),
    },
    pins={
        'In1': (-34, -3, 'W'),
        'In2': (19, -3, 'E'),
        'In3': (2, -9, 'N'),
        'Out1': (-34, 25, 'W'),
        'Out2': (19, 25, 'E'),
        'Out3': (8, -9, 'N'),
    },
    once=9,
    twice=4,
)

TWINS = Kind(
    parts={
        'any': (-12, -5, 'r0'),
        'near': (0, 1, 'r90'),
        'gate': (-1, 12, 'r90'),
        'once': (-27, 4, 'r270'),
        'twice': (-27, 18, 'm0'),
        'busy': (-12, 7, 'r180'),
        'lamp': (11, 15, 'm0'),
        'above': (15, 7, 'r0'),
        'cross': (14, -6, 'r180'),
    },
    pins={
        'In1': (-33, 3, 'W'),
        'In2': (32, 3, 'E'),
        'In3': (5, -7, 'N'),
        'Out1': (-33, 27, 'W'),
        'Out2': (32, 27, 'E'),
        'Out3': (13, -7, 'N'),
    },
    once=9,
    twice=4,
)


def tile(name: str, kind: Kind, head: bool = False, tail: bool = False) -> Circuit:
    """A cell, with an electron that is its head at the start, or that was its head one generation ago."""
    circuit = Circuit(name, period=PERIOD)

    def add(part: str, element: Model) -> Part:
        x, y, orientation = kind.parts[part]
        return circuit.add(element, at=(x, y), orientation=orientation)

    pins = {
        pin: (circuit.add_input if pin.startswith('In') else circuit.add_output)(pin, at=(x, y), facing=facing)
        for pin, (x, y, facing) in kind.pins.items()
    }

    near = add('near', Or() if kind is PLAIN else NotAllEqual() if kind is JUNCTION else Xor())
    gate = add('gate', Nimply())
    once = add('once', Shift(kind.once, PERIOD))
    twice = add('twice', Shift(kind.twice, PERIOD))
    busy = add('busy', Or())
    lamp = add('lamp', Lamp())

    # What is a head or a tail already cannot become a head.
    busy.Y >> gate.B
    start = near.Y >> gate.A
    gate.Y >> once.A
    once.Y >> busy.B
    gone = once.Y >> twice.A
    twice.Y >> busy.A

    def show() -> None:
        gate.Y >> lamp.A

    def sides() -> None:
        if kind is PLAIN:
            pins['In1'] >> near.B
            pins['In2'] >> near.A
        else:
            above, cross = add('above', Shift(1, PERIOD)), add('cross', Cross())
            gate.Y >> above.A
            above.Y >> cross.A
            pins['In2'] >> cross.B
            if kind is JUNCTION:
                pins['In1'] >> near.C
                pins['In3'] >> near.B
                cross.Z >> near.A
            else:
                either = add('any', Or())
                pins['In1'] >> either.B
                pins['In3'] >> either.A
                either.Y >> near.B
                cross.Z >> near.A
            cross.Y >> pins['Out3']
        gate.Y >> pins['Out1']
        gate.Y >> pins['Out2']

    if kind is JUNCTION:
        show()
        sides()
    else:
        sides()
        show()

    if head:
        start.put(2)
    if tail:
        gone.put(12)
    return circuit
