import contextlib

from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wirematrix import HEAD, Entity
from wirematrix.golly import find_bgolly, read_pattern
from wirematrix.library import Xor
from wirematrix.project import load_module

EXAMPLE = curfile().dirname().sibling('example', 'basic', 'xor', 'xor_gate.py')

with subtest('Signals'):
    e = Entity(Xor)
    e.input['A'] = True
    e.logic()
    is_deeply_ok(dict(e.output), {'Y': True}, 'output')
    is_deeply_ok(dict(Entity(Xor).input), {'A': False, 'B': False}, 'not shared by instances')
    throws_ok(lambda: e.input.update(C=True), KeyError, 'unknown port')

with subtest('example/basic/xor/xor_gate.py'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    with tempdir() as directory, contextlib.chdir(directory):
        load_module(EXAMPLE).render()
        grid = read_pattern('Xor.rle').run(4)
    heads = [point for point, state in grid.items() if state == HEAD]
    is_deeply_ok(heads, [(5, 6)], 'A=1, B=0: the head is on Y after the delay')

done_testing()
