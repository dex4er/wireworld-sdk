"""The signs between the numbers, made of the same bars of light as the digits. They never change, so each one has a clock of its own.

A bar needs a signal all the time, or it goes dark. In a real display such a sign is a bar too, which is wired to the supply for ever. WireWorld
has no supply, and what comes closest is the fastest clock that there is: a ring of 6 cells with two electrons, which gives a signal every
3 generations. A wire cannot hold more, so the signs are as bright as the digits.
"""

from wirematrix import Circuit, Composite
from wirematrix.library import Bar, Clock

# The distance between two signals, as in the bars of the digits.
FAST = 3
WIRES = 8
# A bar with the free cells at its sides.
THICK = 2 * WIRES + 1
# So many cells, and after so many signals of the clock the bars have been full for long.
LONG = 56
ARM = 26


def plus() -> Circuit:
    circuit = Circuit('Plus')
    clock = circuit.add(Clock(FAST), at=(-10, -12))
    middle = circuit.add(Bar(LONG, WIRES), at=(0, 0))
    upper = circuit.add(Bar(ARM, WIRES), at=(LONG // 2 - WIRES, -ARM - 1), orientation='r90')
    lower = circuit.add(Bar(ARM, WIRES), at=(LONG // 2 - WIRES, THICK), orientation='r270')

    clock.Y >> middle.A
    clock.Y >> upper.A
    clock.Y >> lower.A
    return circuit


def equals() -> Circuit:
    circuit = Circuit('Equals')
    clock = circuit.add(Clock(FAST), at=(-12, 12))
    upper = circuit.add(Bar(LONG, WIRES), at=(0, 0))
    lower = circuit.add(Bar(LONG, WIRES), at=(0, 24))

    clock.Y >> upper.A
    clock.Y >> lower.A
    return circuit


class Plus:
    """A plus that is always lit. Two bars cannot cross, or the electrons of one would run into the other, so it is made of three."""

    # The clock is at the left. One bar goes through the middle, and the arms get their signals from the outer ends.
    shapes = [Composite(plus, turn=LONG)]
    # A chip has a supply, so the lights are just connected to it.
    verilog = "assign {light_Bar, light_Bar_2, light_Bar_3} = 3'b111;"

    def logic(self) -> None:
        """Nothing comes out of it."""


class Equals:
    """Two bars, one above the other, that are always lit."""

    # The wire of the clock parts before the bars.
    shapes = [Composite(equals, turn=LONG)]
    # A chip has a supply, so the lights are just connected to it.
    verilog = "assign {light_Bar, light_Bar_2} = 2'b11;"

    def logic(self) -> None:
        """Nothing comes out of it."""
