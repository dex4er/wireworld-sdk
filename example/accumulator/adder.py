"""The serial adder for the accumulator, the same as in example/serial-adder, where it is explained.

It takes two numbers bit by bit, the lowest one first, with a signal on C for each pair of bits. The bits of the sum come out
on S, 97 generations later, and the carry waits inside for the next pair.
"""

from wireworld import Circuit
from wireworld.library import And, Cross, FlipFlopD, Or, Xor

# The time from one bit to the next one, in generations. The carry needs it to get back.
TICK = 108
# The rhythm of the flip-flop.
PERIOD = 6


def half_adder(name: str) -> Circuit:
    """The sum of two bits, and the carry when both are 1."""
    circuit = Circuit(name, period=PERIOD)
    a = circuit.add_input('A', at=(-3, 1))
    b = circuit.add_input('B', at=(-3, 11))
    different = circuit.add(Xor, at=(12, -2), variant=0)
    both = circuit.add(And, at=(13, 10), variant=0)
    cross = circuit.add(Cross, at=(0, 0), variant=0)

    a >> different.A
    a >> cross.A
    b >> cross.B
    b >> both.B
    cross.Z >> different.B
    cross.Y >> both.A
    different.Y >> circuit.add_output('Sum', at=(24, -5))
    both.Y >> circuit.add_output('Carry', at=(24, 10))
    return circuit


def serial_adder(name: str) -> Circuit:
    """The adder itself. C is the clock, and Carry is what it adds to the bits of this tick."""
    circuit = Circuit(name, period=PERIOD)
    clock = circuit.add_input('C', at=(-3, 6))
    a = circuit.add_input('A', at=(-3, 41))
    b = circuit.add_input('B', at=(-3, 53))

    # The full adder.
    first = circuit.add(half_adder('First'), at=(0, 40))
    second = circuit.add(half_adder('Second'), at=(33, 18))
    either = circuit.add(Or, at=(59, 37), variant=0)
    # The way of the carry to the next bits.
    cross = circuit.add(Cross, at=(65, 26), variant=0)
    kept = circuit.add(FlipFlopD, at=(63, 10), orientation='r180', variant=1)
    gate = circuit.add(And, at=(29, 14), orientation='m270', variant=0)

    a >> first.A
    b >> first.B
    gate.Y >> second.A
    first.Sum >> second.B
    second.Carry >> either.A
    first.Carry >> either.B
    second.Sum >> cross.A
    either.Y >> cross.B
    cross.Z >> kept.D
    clock >> gate.A
    clock >> kept.C
    kept.Q >> gate.B
    cross.Y >> circuit.add_output('S', at=(78, 34))
    gate.Y >> circuit.add_output('Carry', at=(-3, 32), facing='W')
    return circuit
