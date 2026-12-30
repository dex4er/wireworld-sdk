"""The Python side of an element: a class with its ports as attributes and its logic()."""

from __future__ import annotations

import importlib.util
import inspect
from collections.abc import Iterable, Iterator, MutableMapping
from types import ModuleType
from typing import TYPE_CHECKING, Any

from Pyjo.File import File, path

from .element import Element, load_element
from .golly import write_pattern
from .grid import CONDUCTOR, HEAD, TAIL, Grid

if TYPE_CHECKING:
    from .circuit import Circuit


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
            raise KeyError(f"no such port: {name}")
        return name

    def __getitem__(self, name: str) -> bool:
        return bool(getattr(self._instance, self._check(name)))

    def __setitem__(self, name: str, value: bool) -> None:
        setattr(self._instance, self._check(name), bool(value))

    def __delitem__(self, name: str) -> None:
        raise TypeError("ports cannot be removed")

    def __iter__(self) -> Iterator[str]:
        return iter(self._names)

    def __len__(self) -> int:
        return len(self._names)


class Entity:
    """An object with logic(), joined with its definition.

    The definition is the attribute element of the object, for a class that makes its shape
    from parameters, or the YAML file of the same name next to the module of the class.
    """

    def __init__(self, what: Any, element: Element | None = None) -> None:
        self.instance = what() if isinstance(what, type) else what
        if element is None:
            element = getattr(self.instance, "element", None)
        if element is None:
            element = load_element(twin(inspect.getfile(type(self.instance)), "yaml"))
        self.element = element
        self.input = Signals(self.instance, element.variants[0].inputs)
        self.output = Signals(self.instance, element.variants[0].outputs)

    def logic(self) -> None:
        self.instance.logic()


def twin(source: str | File, extension: str) -> File:
    """The file with the same name and another extension."""
    source = path(source)
    return source.sibling(f"{source.basename(f'.{source.extname}')}.{extension}")


def load_module(source: str | File) -> ModuleType:
    source = path(source).to_abs()
    spec = importlib.util.spec_from_file_location(source.basename(".py"), source)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_class(definition: str | File, name: str) -> type:
    """The class of a definition: the one called name in the .py file next to the .yaml."""
    return getattr(load_module(twin(definition, "py")), name)


def render_entity(
    entity: Entity | Circuit, target: str | File | None = None, variant: int = 0, leads: int = 4
) -> File:
    """Write the element with a wire on each port and an electron on each input that is set.

    The heads start on the input ports, so an output fires in the generation of its delay.
    """
    shape = entity.element.variants[variant]
    grid = Grid(shape.cells)
    for port in shape.ports.values():
        for i in range(1, leads + 1):
            grid[port.at[0] + i * port.facing[0], port.at[1] + i * port.facing[1]] = CONDUCTOR
    for name, port in shape.inputs.items():
        if entity.input[name]:
            grid[port.at] = HEAD
            if leads:
                grid[port.at[0] + port.facing[0], port.at[1] + port.facing[1]] = TAIL
    target = path(target or f"{entity.element.name}.mc")
    write_pattern(target, grid)
    return target
