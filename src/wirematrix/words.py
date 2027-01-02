"""Numbers on the wires of a circuit: side by side, a wire for each bit, or one bit after another."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence

from .verify import Inputs, Outputs


class WordError(ValueError):
    pass


def _groups(names: Iterable[str]) -> dict[str, list[str]]:
    """The names that differ only in the number of their bit, as A0 and A1, under a common one, from the lowest bit.

    The number tells which bit it is, or how much it is worth, as in B1, B2, B4 and B8.
    """
    names = list(names)
    split = {name: re.fullmatch(r'(.*\D)(\d+)', name) for name in names}
    found: dict[str, dict[int, str]] = {}
    for name, parts in split.items():
        if parts:
            found.setdefault(parts[1], {})[int(parts[2])] = name
    groups: dict[str, list[str]] = {}
    for name, parts in split.items():
        bits = found[parts[1]] if parts else {}
        count = len(bits)
        orders = (list(range(count)), [1 << bit for bit in range(count)])
        if parts and count > 1 and parts[1] not in names and sorted(bits) in orders:
            groups[parts[1]] = [bits[number] for number in sorted(bits)]
        else:
            groups[name] = [name]
    return groups


class Words:
    """Makes slots of a circuit from numbers, and numbers from its answers.

    With bits, each input and output is a wire of its own, and a number takes so many slots on it, from
    the lowest bit on. Without it, a number takes one slot, on all the wires of its name.
    """

    def __init__(self, inputs: Iterable[str], outputs: Iterable[str], bits: int | None = None) -> None:
        if bits is not None and bits < 1:
            raise WordError(f'a number has at least one bit, not {bits}')
        self.bits = bits
        # How many slots a number takes.
        self.slots = bits or 1
        self._pins = list(inputs)
        self.inputs = _groups(self._pins) if bits is None else {name: [name] for name in self._pins}
        outputs = list(outputs)
        self.outputs = _groups(outputs) if bits is None else {name: [name] for name in outputs}

    def split(self, values: Mapping[str, object]) -> list[Inputs]:
        """The slots for these numbers. An input that is not there has no signals."""
        slots: list[Inputs] = [dict.fromkeys(self._pins, False) for _ in range(self.slots)]
        for name, value in values.items():
            # A single bit of a number may be given as well.
            pins = self.inputs.get(name) or ([name] if name in self._pins else None)
            if not pins:
                raise WordError(f'no input {name}, there is {", ".join(self.inputs) or "none"}')
            if any(pin != name and pin in values for pin in pins):
                raise WordError(f'{name} is given twice, as a number and as its bits')
            width = self.bits or len(pins)
            # True and False are numbers in Python as well.
            if not isinstance(value, int) or not 0 <= value < 1 << width:
                raise WordError(f'{name} is a number from 0 to {(1 << width) - 1}, not {value!r}')
            for bit in range(width):
                slot, pin = (bit, pins[0]) if self.bits else (0, pins[bit])
                slots[slot][pin] = bool(value >> bit & 1)
        return slots

    def join(self, answers: Sequence[Outputs]) -> dict[str, int]:
        """The numbers of the answers to the slots of one split()."""
        numbers: dict[str, int] = {}
        for name, pins in self.outputs.items():
            signals = [answer[pins[0]] for answer in answers] if self.bits else [answers[0][pin] for pin in pins]
            numbers[name] = sum(signal << bit for bit, signal in enumerate(signals))
        return numbers

    def describe(self, names: Mapping[str, list[str]]) -> str:
        """Names of numbers, with how many bits each of them has."""
        widths = {name: self.bits or len(pins) for name, pins in names.items()}
        return ', '.join(f'{name} of {width} bits' if width > 1 else name for name, width in widths.items())
