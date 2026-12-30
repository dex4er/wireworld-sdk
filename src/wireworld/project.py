"""Files of a project: definitions with their classes, and scripts with circuits."""

from __future__ import annotations

import importlib.util
import runpy
import sys
from types import ModuleType

from Pyjo.File import File, curfile, path

from .circuit import Circuit

LIBRARY = curfile().sibling('library')


def find_file(name: str) -> File:
    """A file of the project, or an element of the library by its name, as Xor."""
    file = path(name)
    if file.extname:
        return file
    stem = file.basename().lower()
    gate = LIBRARY.child(f'{stem}_gate.yaml')
    return gate if gate.exists else LIBRARY.child(f'{stem}.yaml')


def twin(source: str | File, extension: str) -> File:
    """The file with the same name and another extension."""
    source = path(source)
    return source.sibling(f'{source.basename(f".{source.extname}")}.{extension}')


def load_module(source: str | File) -> ModuleType:
    source = path(source).to_abs()
    # A name of its own, as circuit.py of a project may be the name of another module.
    name = f'wireworld_project_{source.basename(".py")}'
    spec = importlib.util.spec_from_file_location(name, source)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    # inspect finds the file of a class through its module.
    sys.modules[name] = module
    # The script imports its neighbours, as it does when Python runs it.
    sys.path.insert(0, str(source.dirname()))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


def load_class(definition: str | File, name: str) -> type:
    """The class of a definition: the one called name in the .py file next to the .yaml."""
    return getattr(load_module(twin(definition, 'py')), name)


def run_script(source: str | File, args: list[str]) -> list[Circuit]:
    """Run a script as Python does, and return the circuits in its variables."""
    script = str(path(source).to_abs())
    argv, sys.argv = sys.argv, [str(source), *args]
    sys.path.insert(0, str(path(script).dirname()))
    try:
        return _circuits(runpy.run_path(script, run_name='__main__'))
    finally:
        sys.path.pop(0)
        sys.argv = argv


def _circuits(variables: dict[str, object]) -> list[Circuit]:
    return list(dict.fromkeys(v for v in variables.values() if isinstance(v, Circuit)))


def load_circuits(source: str | File) -> list[Circuit]:
    """The circuits in the variables of a script, made anew by each call."""
    circuits = _circuits(vars(load_module(source)))
    if not circuits:
        raise ValueError(f'{source}: no variable of the module is a Circuit')
    return circuits
