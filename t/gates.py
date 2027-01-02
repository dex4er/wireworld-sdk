"""The animations and the list of shapes in docs/gates, compared with the gates. With UPDATE=1 they are made anew."""

import os
import re

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix.project import load_module

DOCS = curfile().dirname().sibling('docs', 'gates')
BLOCK = re.compile(r'```text\n(.*?)```\n', re.DOTALL)
ROW = re.compile(r'^\| `(\w+)` +\|.*\| +([01]) +\| +([01]) +\| +([01]) +\| +([01]) +\|$', re.MULTILINE)

gates = load_module(DOCS.child('gates.py'))
readme = DOCS.child('README.md')
text = readme.slurp('UTF-8') or ''

if os.environ.get('UPDATE'):
    text = BLOCK.sub(lambda _: f'```text\n{gates.shapes()}```\n', text)
    readme.spew(text, 'UTF-8')

is_deeply_ok(BLOCK.findall(text), [gates.shapes()], 'the list of shapes')

tables = {name: ''.join(bits) for name, *bits in ROW.findall(text)}
for gate in gates.GATES:
    name = gate.__name__
    picture = gates.file(gate)
    if os.environ.get('UPDATE'):
        picture.spew(gates.animation(gate))
    ok(picture.exists and picture.slurp() == gates.animation(gate), f'{name}: the animation')
    ok(f']({picture.basename()})' in text and f'\n## {name}\n' in text, f'{name}: its place in the README')
    if name != 'Not':
        is_ok(tables.get(name), gates.table(gate), f'{name}: the table of truth')

done_testing()
