"""The colours that one can choose, and where they come to."""

import contextlib
import io
import os
import re
from unittest import mock

from Pyjo.File import tempdir
from Pyjo.Test import *

from wirematrix import Entity, render_entity
from wirematrix.cli import main
from wirematrix.colours import Colours
from wirematrix.library import Xor

os.environ.pop('WIREMATRIX_COLORS', None)
USUAL = Colours()

with subtest('From a text'):
    ok(USUAL.changed('') == USUAL, 'nothing')
    chosen = USUAL.changed(' Head = yellow, tail=#B08000,')
    is_deeply_ok((chosen.head, chosen.tail), ((255, 255, 0), (176, 128, 0)), 'words and numbers')
    is_deeply_ok((chosen.wire, chosen.empty), (USUAL.wire, USUAL.empty), 'the others stay')
    for text, message in (
        ('red', 'not as red'),
        ('heads=red', 'for empty, head, tail, wire, line, not as heads=red'),
        ('head=', 'not nothing'),
        ('head=pinkish', 'not pinkish'),
        ('head=#fff', 'not #fff'),
    ):
        throws_ok(lambda text=text: USUAL.changed(text), re.compile(message), message)

with subtest('From the environment'), mock.patch.dict(os.environ, WIREMATRIX_COLORS='head=red,tail=navy'):
    chosen = Colours.chosen('tail=lime')
    is_deeply_ok((chosen.head, chosen.tail), ((255, 0, 0), (0, 255, 0)), 'and the option is stronger')


def export(directory: str, *options: str) -> tuple[int, str]:
    errors = io.StringIO()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
        code = main(['export', 'Xor', '-o', directory, *options])
    return code, errors.getvalue()


with subtest('In files'), tempdir() as directory:
    like_ok(
        render_entity(Entity(Xor), directory.child('a.rle')).slurp('UTF-8'), r'\n1 255 244 160\n2 0 128 255\n', 'usual'
    )
    text = render_entity(Entity(Xor), directory.child('b.rle'), colors='head=red', source='https://example.com/b')
    like_ok(text.slurp('UTF-8'), r'\n#C source: https://example.com/b\n#C made with .*(.*\n)+1 255 0 0\n', 'others')
    message = re.compile('have colors')
    throws_ok(lambda: render_entity(Entity(Xor), directory.child('b.mc'), colors='head=red'), message, 'not in .mc')

    for kind in ('png', 'gif', 'rle'):
        is_deeply_ok(export(str(directory), '--format', kind, '--colors', 'wire=#010203'), (0, ''), kind)
        files = [file for file in directory.list().each() if str(file.basename()).startswith('Xor')]
        wanted = b'\n3 1 2 3\n' if kind == 'rle' else Colours(wire=(1, 2, 3)).palette
        found = [file for file in files if file.extname == kind]
        ok(found and all(wanted in file.slurp() for file in found), 'the colours are there')
    for kind in ('mc', 'mermaid', 'svg', 'text'):
        code, errors = export(str(directory), '--format', kind, '--colors', 'wire=red')
        is_ok(code, 1, f'not with {kind}')
        like_ok(errors, f'{kind} has no colors', 'and why')

done_testing()
