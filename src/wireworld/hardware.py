"""What an element is on a chip that is not made of cells: a few lines of Verilog, and its state at the start."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from textwrap import dedent


@dataclass(frozen=True)
class Hardware:
    """The attribute verilog of an element that remembers something. Without a state the lines alone are enough there.

    The lines stand between the ports, which have the names that they have in the class. Besides them there are clk, reset and
    tick: a state changes with clk, and only when tick is 1. What shines sets an output light, or light_A for a part called A.
    """

    lines: str | Sequence[str]
    # What is different in two elements of the class, as the state after a reset.
    parameters: Mapping[str, str | int] = field(default_factory=dict[str, str | int])
    # Whether it works several times in a tick of the circuit around. The lines tell what comes out of all that together.
    often: bool = False

    @property
    def body(self) -> str:
        """The lines without the indentation of the code around them. Each part has one of its own."""
        parts = [self.lines] if isinstance(self.lines, str) else self.lines
        return '\n'.join(dedent(part).strip() for part in parts)


def literal(number: int, bits: int) -> str:
    """A number of so many bits."""
    return f"{bits}'d{number}"


def binary(states: Iterable[bool]) -> str:
    """Bits one beside another, from the lowest one, which Verilog writes at the right."""
    digits = ''.join('1' if on else '0' for on in states)[::-1]
    return f"{len(digits)}'b{digits}"


def together(names: Iterable[str]) -> str:
    """Ports as one number, from the lowest one."""
    return f'{{{", ".join(reversed([*names]))}}}'


def flip_flops(name: str, following: str, start: str = 'START', when: str = 'tick') -> str:
    """The lines for a state that gets a new value with each tick."""
    return f"""
always @(posedge clk)
    if (reset) {name} <= {start};
    else if ({when}) {name} <= {following};
"""
