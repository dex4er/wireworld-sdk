"""Files of a project: scripts with classes of elements and with circuits."""

from __future__ import annotations

import contextlib
import importlib.util
import runpy
import sys
from collections.abc import Generator, Mapping
from types import ModuleType
from typing import cast

from Pyjo.File import File, path

from . import library
from .circuit import Circuit
from .entity import Model

type Subject = Circuit | type[Model]

# The directories of the scripts that have been loaded.
_directories: set[str] = set()


def find_element(name: str) -> type[Model]:
    """An element of the library by its name, as Xor."""
    known = {kind.__name__: kind for kind in _elements(vars(library))}
    if name not in known:
        raise ValueError(f'{name} is not an element of the library with shapes, as {", ".join(known)}')
    return known[name]


@contextlib.contextmanager
def _neighbours(directory: str) -> Generator[None]:
    """Let a script import the files beside it, as it does when Python runs it."""
    # Another project may have a file of the same name, and Python would give the one that it has already.
    for name, module in list(sys.modules.items()):
        file = getattr(module, '__file__', None)
        if file and name != '__main__' and '.' not in name and str(path(file).dirname()) in _directories - {directory}:
            del sys.modules[name]
    _directories.add(directory)
    sys.path.insert(0, directory)
    try:
        yield
    finally:
        sys.path.remove(directory)


def load_module(source: str | File) -> ModuleType:
    source = path(source).to_abs()
    # A name of its own, as circuit.py of a project may be the name of another module.
    name = f'wirematrix_project_{source.basename(".py")}'
    spec = importlib.util.spec_from_file_location(name, source)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    with _neighbours(str(source.dirname())):
        # The types of the ports of a class are looked up in its module.
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return module


def run_script(source: str | File, args: list[str]) -> list[Circuit]:
    """Run a script as Python does, and return the circuits in its variables and in lists there."""
    script = str(path(source).to_abs())
    argv, sys.argv = sys.argv, [str(source), *args]
    try:
        with _neighbours(str(path(script).dirname())):
            return _circuits(runpy.run_path(script, run_name='__main__'))
    finally:
        sys.argv = argv


def _circuits(variables: dict[str, object]) -> list[Circuit]:
    circuits: list[Circuit] = []
    for value in variables.values():
        values = cast('list[object]', value) if isinstance(value, list) else [value]
        circuits += [v for v in values if isinstance(v, Circuit)]
    return list(dict.fromkeys(circuits))


def _elements(variables: Mapping[str, object]) -> list[type[Model]]:
    """The classes with shapes. The others need parameters to make theirs."""
    return [v for v in variables.values() if isinstance(v, type) and hasattr(v, 'shapes') and hasattr(v, 'logic')]


def load_circuits(source: str | File) -> list[Circuit]:
    """The circuits in the variables of a script, made anew by each call."""
    circuits = _circuits(vars(load_module(source)))
    if not circuits:
        raise ValueError(f'{source}: no variable of the module is a Circuit')
    return circuits


def load_subjects(source: str) -> list[Subject]:
    """The elements that a script defines and its circuits, or an element of the library by its name."""
    if not path(source).extname:
        return [find_element(source)]
    module = load_module(source)
    # The ones that it imports are of another file.
    elements = [kind for kind in _elements(vars(module)) if kind.__module__ == module.__name__]
    subjects = [*elements, *_circuits(vars(module))]
    if not subjects:
        raise ValueError(f'{source}: no element and no circuit there')
    return subjects
