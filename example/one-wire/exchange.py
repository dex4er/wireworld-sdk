"""Both ends of a wire that four calls share: the sender with a multiplexer, and the receiver with a demultiplexer.

    D0 --+                                    +--> Y0
    D1 --+-- MUX ------- one wire ------- DMUX --> Y1
    D2 --+    ^                            ^  +--> Y2
    D3 --+    |                            |  +--> Y3
           counter                      counter

A counter goes 0, 1, 2, 3 and begins anew, and the multiplexer puts the call of this number on the wire. So each of them has the wire for one signal in
four, always in the same order. At the other end the demultiplexer gives each signal to the one whose turn it is.

Nothing on the wire tells whose signal it is. The only way to know is to count along, so there is a counter at each end, and both have to be in step. When
the one of the receiver is late by one, everybody gets the call of the neighbour. Real lines send a special bit after each round, so that the receiver can
find its place. Here both counters start together, and the one of the receiver is behind by as many signals as there are on the way.

How it is built in WireWorld:

- A counter to 4 is a loop for each bit of the number, with 4 places. The one of S0 holds 0, 1, 0, 1, and the one of S1 holds 0, 0, 1, 1. Its electrons go around for ever, a round for
  each turn of all the callers.

- Four inputs take three multiplexers. Two of them choose from the pairs with S0, and the third one takes one of both with S1. The receiver is the same
  in a mirror: S1 comes first and chooses a pair, and S0 one of the two.

- No wires cross. S0 has to get to two switches, so it comes from between them, and the upper one is upside down. This is why the call 1 is above the call 0.
"""

from wireworld import Circuit
from wireworld.library import Demultiplexer, Memory, Multiplexer

# The distance between two signals on the wire.
STEP = 6
CALLS = 4
# The numbers of the calls from the top to the bottom.
ORDER = [1, 0, 2, 3]


def counter(bit: int, late: int = 0) -> Memory:
    """A loop with this bit of the numbers 0, 1, 2 and 3, which come so many signals later."""
    turns = [(place - late) % CALLS for place in range(CALLS)]
    return Memory(sum((number >> bit & 1) << place for place, number in enumerate(turns)), CALLS, STEP)


def sender() -> Circuit:
    circuit = Circuit('Sender', period=STEP)
    calls = {
        number: circuit.add_input(f'D{number}', at=(0, y)) for number, y in zip(ORDER, (2, 10, 22, 24), strict=True)
    }

    s0 = circuit.add(counter(0), at=(0, 12))
    s1 = circuit.add(counter(1), at=(30, 0))
    low = circuit.add(Multiplexer, at=(9, 0), orientation='m180')
    high = circuit.add(Multiplexer, at=(19, 14))
    last = circuit.add(Multiplexer, at=(35, 12))

    calls[0] >> low.A
    calls[1] >> low.B
    calls[2] >> high.A
    calls[3] >> high.B
    s0.Q >> low.S
    s0.Q >> high.S
    low.Y >> last.A
    high.Y >> last.B
    s1.Q >> last.S
    last.Y >> circuit.add_output('Y', at=(53, 17))

    circuit.add_label('S0', s0)
    circuit.add_label('S1', s1)
    return circuit


def receiver(late: int) -> Circuit:
    """The counter is behind the one of the sender by so many signals."""
    circuit = Circuit('Receiver', period=STEP)
    wire = circuit.add_input('A', at=(0, 18))

    s1 = circuit.add(counter(1, late), at=(5, 4))
    s0 = circuit.add(counter(0, late), at=(23, 15), orientation='r180')
    first = circuit.add(Demultiplexer, at=(5, 15))
    low = circuit.add(Demultiplexer, at=(20, 0), orientation='m180')
    high = circuit.add(Demultiplexer, at=(23, 26))
    calls = {
        number: circuit.add_output(f'Y{number}', at=(33, y)) for number, y in zip(ORDER, (4, 10, 33, 35), strict=True)
    }

    wire >> first.A
    s1.Q >> first.S
    first.Y >> low.A
    first.Z >> high.A
    s0.Q >> low.S
    s0.Q >> high.S
    low.Y >> calls[0]
    low.Z >> calls[1]
    high.Y >> calls[2]
    high.Z >> calls[3]

    circuit.add_label('S0', s0)
    circuit.add_label('S1', s1)
    return circuit
