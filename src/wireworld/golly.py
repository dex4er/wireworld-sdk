"""RLE patterns, and bgolly, Golly's command line simulator, for everything else.

RLE is the only format handled here. bgolly converts the others and runs the patterns.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from collections.abc import Iterable, Iterator
from itertools import groupby

from Pyjo.File import File, path, tempdir

from .grid import EMPTY, Grid


class GollyError(RuntimeError):
    pass


def write_pattern(target: str | File, grid: Grid, comments: Iterable[str] = ()) -> None:
    """Write .rle directly, or .mc through bgolly."""
    target = path(target)
    if target.extname == 'rle':
        target.spew(to_rle(grid, comments), 'UTF-8')
    elif target.extname == 'mc':
        with tempdir() as directory:
            source = directory.child('pattern.rle').spew(to_rle(grid, comments), 'UTF-8')
            bgolly(source, target)
    else:
        raise ValueError(f'{target}: Golly saves only .rle and .mc')


def read_pattern(source: str | File) -> Grid:
    """Read .rle directly, or any format that Golly opens through bgolly."""
    source = path(source)
    if source.extname == 'rle':
        return from_rle(slurp_rle(source))
    with tempdir() as directory:
        converted = directory.child('pattern.rle')
        bgolly(source, converted)
        return from_rle(slurp_rle(converted))


def slurp_rle(source: File) -> str:
    # The pattern is ASCII, but comments of old files come in any encoding.
    return source.slurp('ISO-8859-1') or ''


def to_rle(grid: Grid, comments: Iterable[str] = ()) -> str:
    x0, y0, x1, y1 = grid.bounds()
    lines = [f'#C {comment}' for comment in comments]
    lines.append(f'x = {x1 - x0 + 1}, y = {y1 - y0 + 1}, rule = WireWorld')
    lines.append('')
    for token in [*_encode(grid), '!']:
        if len(lines[-1]) + len(token) > 70:
            lines.append('')
        lines[-1] += token
    return '\n'.join(lines) + '\n'


def _encode(grid: Grid) -> Iterator[str]:
    def token(count: int, char: str) -> str:
        return f'{count if count > 1 else ""}{char}'

    x0, y0, x1, y1 = grid.bounds()
    newlines = 0
    for y in range(y0, y1 + 1):
        row = [grid.get((x, y), EMPTY) for x in range(x0, x1 + 1)]
        while row and row[-1] == EMPTY:
            row.pop()
        if row and newlines:
            yield token(newlines, '$')
            newlines = 0
        for state, run in groupby(row):
            yield token(len(list(run)), '.ABC'[state])
        newlines += 1


def from_rle(text: str) -> Grid:
    lines = [line for line in text.split('\n') if not line.startswith('#')]
    body = ''.join(line for line in lines if not re.match(r'\s*x\s*=', line))
    grid = Grid()
    x = y = 0
    for count, char in re.findall(r'(\d*)([^\d\s])', body):
        n = int(count or 1)
        if char == '!':
            break
        if char == '$':
            x, y = 0, y + n
            continue
        if char not in '.ABC':
            raise ValueError(f'not a WireWorld pattern: unexpected {char!r}')
        if char != '.':
            for i in range(n):
                grid[x + i, y] = '.ABC'.index(char)
        x += n
    return grid


def open_golly(files: Iterable[File]) -> None:
    """Show patterns in the window of Golly, without waiting until it is closed."""
    names = [str(file.to_abs()) for file in files]
    program = os.environ.get('GOLLY')
    if sys.platform == 'darwin' and (not program or program.endswith('.app')):
        # An application starts through open, which hands the files over to a running Golly.
        bundle = path(find_bgolly() or '').realpath().sibling('Golly.app')
        app = ['-a', program or str(bundle)] if program or bundle.exists else ['-b', 'net.sourceforge.golly']
        result = subprocess.run(['open', *app, *names], capture_output=True, text=True)
        if result.returncode:
            raise GollyError(f'Golly does not open: {result.stderr.strip()}')
        return
    program = program or shutil.which('golly')
    if not program:
        raise GollyError('golly not found: install Golly or set GOLLY')
    quiet = subprocess.DEVNULL
    subprocess.Popen([program, *names], stdin=quiet, stdout=quiet, stderr=quiet, start_new_session=True)


def find_bgolly() -> str | None:
    return os.environ.get('BGOLLY') or shutil.which('bgolly')


def bgolly(pattern: File, output: File, generations: int = 0) -> None:
    """Run a pattern and save the result; both formats follow the suffixes of the files."""
    binary = find_bgolly()
    if not binary:
        raise GollyError('bgolly not found: install Golly or set BGOLLY')
    # Homebrew links only the binary; the rules stay next to the real one.
    rules = os.environ.get('GOLLY_RULES') or path(binary).realpath().sibling('Rules')
    # The default algorithm knows only two-state rules and WireWorld needs RuleLoader.
    command = [binary, '-q', '-q', '-a', 'RuleLoader', '-s', f'{rules}/', '-r', 'WireWorld']
    command += ['-m', str(generations), '-o', str(output), str(pattern)]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise GollyError(f'{" ".join(command)}\n{result.stdout}{result.stderr}')


def bgolly_engine(grid: Grid, generations: int) -> Grid:
    """Grid.run() done by Golly."""
    with tempdir() as directory:
        before = directory.child('before.rle').spew(to_rle(grid), 'UTF-8')
        after = directory.child('after.rle')
        bgolly(before, after, generations)
        # RLE has no position. WireWorld never adds or removes a cell of a wire, so the
        # bounding box is the same before and after, and its corner restores the position.
        x0, y0, _, _ = grid.bounds()
        return from_rle(slurp_rle(after)).map(lambda p: (p[0] + x0, p[1] + y0))
