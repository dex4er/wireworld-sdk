"""The circuit that turns a request of ping into the reply, while its bits go by.

A computer that gets a request sends the same message back, with two changes:

    type       8, "echo request", becomes 0, "echo reply"
    checksum   grows by what the type has lost

The checksum is a sum of all the words of 16 bits, turned over. When one word gets smaller by 8, this one has to get larger by 8, so nobody has to add up the message again. Routers use the same trick, as they
change a number in each packet that they pass on.

It is a sum of a special kind: a carry that leaves it at the top comes back at the bottom. This is hard for an adder that takes the lowest bit first, as the lowest bit has left long before the last carry is known.
So the checksum goes through the adder twice, one time right after the other, and each time 8 is added:

    period       A brings      the shift register gives   the adder makes
     0 to 15     type          -                          -
    16 to 31     checksum      type                       checksum + 8, and only its carry counts
    32 to 47     identifier    checksum                   checksum + 8 + that carry, which is the new one
    48 and on    the rest      what came before it        nothing that is needed

The adder needs no wire for this. It always keeps the carry for the next pair of bits, and the next one is the lowest bit of the second round.

How it is built in WireWorld:

- Everything else comes from a single signal, the one on Start. Shift registers make it late by 19, 32, 35 and 48 periods. 19 and 35 are the 8 for both rounds, as this is the bit 3 of a word. 32 and 48 turn a flip-flop
  on and off, and this is the window in which both multiplexers take the other way.

- After 19 periods the bit 3 of the checksum comes in, and the bit 3 of the type leaves the shift register. So the same signal adds 8 to one and takes it away from the other.

- The circuit does not know how long the message is. All that comes after the checksum only passes the shift register, so a request with more data needs more time and not more cells.

- One crossing is enough: the message goes over the wire of the window, which has to reach the multiplexers on both sides of it.
"""

from wirematrix import Circuit
from wirematrix.library import Cross, FlipFlopRS, Multiplexer, Nimply, Or, SerialAdder, Shift

STEP = 6
# The bits of a word of the checksum, and how many periods later the reply leaves.
WORD = 16
# The bit of the type that makes a request of a reply.
REQUEST = 3


def echo() -> Circuit:
    """A gets the bits of a message, Start a signal with the first one, and Y gives the reply WORD periods later."""
    circuit = Circuit('Echo', period=STEP)
    message = circuit.add_input('A', at=(0, 30))
    start = circuit.add_input('Start', at=(0, 78))
    # The first round of the sum.
    eight = circuit.add(Shift(WORD + REQUEST, STEP), at=(4, 62))
    opened = circuit.add(Shift(WORD - REQUEST, STEP), at=(24, 56), orientation='m0')
    again = circuit.add(Shift(REQUEST, STEP), at=(15, 52), orientation='m0')
    closed = circuit.add(Shift(WORD - REQUEST, STEP), at=(8, 34), orientation='m0')
    window = circuit.add(FlipFlopRS, at=(0, 30), orientation='m90')
    bridge = circuit.add(Cross, at=(6, 15), orientation='m90')
    late = circuit.add(Shift(WORD, STEP), at=(27, 2), orientation='r90')
    twice = circuit.add(Multiplexer, at=(26, 20), orientation='m180')
    either = circuit.add(Or, at=(31, 41), orientation='m180')
    total = circuit.add(SerialAdder, at=(46, 19))
    chosen = circuit.add(Multiplexer, at=(61, 2), orientation='r270')
    reply = circuit.add(Nimply, at=(70, 0))

    start >> eight.A
    eight.Y >> opened.A
    opened.Y >> again.A
    again.Y >> closed.A
    opened.Y >> window.S
    closed.Y >> window.R
    eight.Y >> either.A
    again.Y >> either.B

    message >> bridge.B
    window.Q >> bridge.A
    bridge.Z >> late.A
    bridge.Z >> twice.A
    late.Y >> twice.B
    window.Q >> twice.S
    twice.Y >> total.A
    either.Y >> total.B
    late.Y >> chosen.A
    total.S >> chosen.B
    bridge.Y >> chosen.S
    chosen.Y >> reply.A
    eight.Y >> reply.B
    reply.Y >> circuit.add_output('Y', at=(75, 1))

    circuit.add_label('19', eight)
    circuit.add_label('13', opened)
    circuit.add_label('3', again)
    circuit.add_label('13', closed)
    circuit.add_label('16', late)
    return circuit
