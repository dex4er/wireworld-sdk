"""The Python side of an element: a class with its ports as attributes and its logic()."""

from __future__ import annotations

import copy
from collections.abc import Iterable, Iterator, MutableMapping
from functools import cached_property
from itertools import product
from typing import Any, Protocol

from .element import Element, define
from .hardware import Hardware

# With more inputs than that, nobody asks which of them an output needs.
MOST_INPUTS = 6


# What an element for the eyes shows: whether it is lit, a character, or the rows of a picture.
type Shows = bool | str | tuple[tuple[bool, ...], ...]


class Model(Protocol):
    """What the class of an element has to have. Its ports are attributes, of the types Input and Output."""

    def logic(self) -> None: ...


class Signals(MutableMapping[str, bool]):
    """The ports of one direction, as a mapping over the attributes of the instance."""

    def __init__(self, instance: Any, names: Iterable[str]) -> None:
        self._instance = instance
        self._names: list[str] = []
        for name in names:
            self.declare(name)

    def declare(self, name: str) -> None:
        self._names.append(name)
        setattr(self._instance, name, False)

    def _check(self, name: str) -> str:
        if name not in self._names:
            raise KeyError(f'no such port: {name}')
        return name

    def __getitem__(self, name: str) -> bool:
        return bool(getattr(self._instance, self._check(name)))

    def __setitem__(self, name: str, value: bool) -> None:
        setattr(self._instance, self._check(name), bool(value))

    def __delitem__(self, name: str) -> None:
        raise TypeError('ports cannot be removed')

    def __iter__(self) -> Iterator[str]:
        return iter(self._names)

    def __len__(self) -> int:
        return len(self._names)


class Entity:
    """An object with logic(), joined with its definition.

    The definition is the list shapes of its class, or the attribute element of the object, for
    a class that makes its cells from parameters.
    """

    def __init__(self, what: Model | type[Model]) -> None:
        self.instance: Model = what() if isinstance(what, type) else what
        element: Element | None = getattr(self.instance, 'element', None)
        if element is None:
            element = define(self.instance, getattr(self.instance, 'shapes', []))
        self.element = element
        self.input = Signals(self.instance, element.variants[0].inputs)
        self.output = Signals(self.instance, element.variants[0].outputs)

    def logic(self) -> None:
        self.instance.logic()

    @property
    def registered(self) -> bool:
        """Whether its outputs do not depend on the signals of the same slot, so that a loop can go through it."""
        return getattr(self.instance, 'registered', False)

    @property
    def moving(self) -> bool:
        """Whether it gives another bit in each period, so a signal that comes back later finds another place there."""
        return getattr(self.instance, 'moving', False)

    @property
    def capacity(self) -> int:
        """How many bits it remembers, which its signals can change."""
        return getattr(self.instance, 'capacity', 0)

    @property
    def constant(self) -> int:
        """How many bits it has inside that never change."""
        return getattr(self.instance, 'constant', 0)

    @property
    def shows(self) -> Shows | None:
        """What one can see on it, when it is there to be looked at. It is a result of logic(), as the outputs are."""
        return getattr(self.instance, 'shows', None)

    @property
    def passes(self) -> dict[str, str]:
        """The outputs that only have the signal of an input, as the other end of its wire, each with this input."""
        return getattr(self.instance, 'passes', {})

    @property
    def symbol(self) -> str:
        """The sign of its function in IEC 60617-12, with a backslash for a negated output, or nothing without one."""
        return getattr(self.instance, 'symbol', '')

    @property
    def role(self) -> str:
        """What the element is among others, when its name also tells how the wires go."""
        return getattr(self.instance, 'role', '') or self.element.name

    @property
    def figure(self) -> str:
        """The name of its shape in the flowcharts of Mermaid, or nothing for the usual one."""
        return getattr(self.instance, 'figure', '')

    @property
    def verilog(self) -> Hardware | str | None:
        """What it is on a chip, for the format verilog-model. Without a memory it can be found out from logic()."""
        return getattr(self.instance, 'verilog', None)

    @cached_property
    def needs(self) -> dict[str, frozenset[str]]:
        """The inputs without which each output is always silent, as both of an AND.

        There are none for an element that remembers something, as its output may come from an earlier signal.
        """
        names = list(self.input)
        nothing = dict.fromkeys(self.output, frozenset[str]())
        if len(names) > MOST_INPUTS:
            return nothing
        needs = dict.fromkeys(self.output, frozenset(names))
        # What it shows is no memory: nothing comes out of it.
        ports = {*self.input, *self.output, 'shows'}

        def state(entity: Entity) -> dict[str, Any]:
            return {name: value for name, value in vars(entity.instance).items() if name not in ports}

        for signals in product((False, True), repeat=len(names)):
            trial = self.copy()
            trial.input.update(zip(names, signals, strict=True))
            trial.logic()
            if state(trial) != state(self):
                return nothing
            present = {name for name, on in trial.input.items() if on}
            needs |= {name: needs[name] & present for name, on in trial.output.items() if on}
        return needs

    def copy(self) -> Entity:
        """One with a state of its own, which logic() may keep in the object. The definition is shared."""
        return copy.deepcopy(self, {id(self.element): self.element})
