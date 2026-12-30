"""The Python side of an element: a class with its ports as attributes and its logic()."""

from __future__ import annotations

import copy
from collections.abc import Iterable, Iterator, MutableMapping
from typing import Any, Protocol

from .element import Element, define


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

    def copy(self) -> Entity:
        """One with a state of its own, which logic() may keep in the object. The definition is shared."""
        return copy.deepcopy(self, {id(self.element): self.element})
