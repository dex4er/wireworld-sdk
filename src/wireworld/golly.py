"""RLE patterns, and bgolly, Golly's command line simulator, for everything else.

RLE is the only format handled here. bgolly converts the others and runs the patterns.
"""

from __future__ import annotations

import contextlib
import os
import re
import shutil
import subprocess
import sys
import time
from collections.abc import Iterable, Iterator
from itertools import groupby

from Pyjo.File import File, path, tempdir

from .colours import Colours
from .grid import EMPTY, Grid, Point

# Where the framework is, for the comments in files.
HOME = 'https://github.com/dex4er/wireworld-sdk'


class GollyError(RuntimeError):
    pass


def write_pattern(target: str | File, grid: Grid, comments: Iterable[str] = (), colours: Colours | None = None) -> None:
    """Write .rle directly, or .mc through bgolly, which has no place for comments and colours."""
    target = path(target)
    if target.extname == 'rle':
        target.spew(to_rle(grid, comments, colours), 'UTF-8')
    elif target.extname == 'mc':
        with tempdir() as directory:
            source = directory.child('pattern.rle').spew(to_rle(grid), 'UTF-8')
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


def to_rle(grid: Grid, comments: Iterable[str] = (), colours: Colours | None = None) -> str:
    """With colours the rule is in the file too, and Golly takes it until it is closed."""
    x0, y0, x1, y1 = grid.bounds()
    lines = [f'#C {comment}' for comment in comments]
    lines.append(f'x = {x1 - x0 + 1}, y = {y1 - y0 + 1}, rule = WireWorld')
    lines.append('')
    for token in [*_encode(grid), '!']:
        if len(lines[-1]) + len(token) > 70:
            lines.append('')
        lines[-1] += token
    if colours:
        lines += ['', *colours.rule()]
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


def _command() -> list[str]:
    """bgolly with the options that WireWorld needs."""
    binary = find_bgolly()
    if not binary:
        raise GollyError('bgolly not found: install Golly or set BGOLLY')
    # Homebrew links only the binary; the rules stay next to the real one.
    rules = os.environ.get('GOLLY_RULES') or path(binary).realpath().sibling('Rules')
    # The default algorithm knows only two-state rules and WireWorld needs RuleLoader.
    return [binary, '-a', 'RuleLoader', '-s', f'{rules}/', '-r', 'WireWorld']


def bgolly(pattern: File, output: File, generations: int = 0) -> None:
    """Run a pattern and save the result; both formats follow the suffixes of the files."""
    command = [*_command(), '-q', '-q', '-m', str(generations), '-o', str(output), str(pattern)]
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


class Session:
    """A bgolly that keeps a pattern and goes on with it when it is told to."""

    # The answer about a cell far from any circuit tells that all the commands before it are done.
    _END: Point = (-999_999_999, -999_999_999)
    # It answers while it reads. With more questions at once both sides would wait for each other, with full pipes.
    _MOST = 1000

    def __init__(self, grid: Grid) -> None:
        with tempdir() as directory:
            x0, y0, _, _ = grid.bounds()
            pattern = f'#CXRLE Pos={x0},{y0}\n{to_rle(grid)}'
            directory.child('start.rle').spew(pattern, 'UTF-8')
            self._process = subprocess.Popen(
                [*_command(), '--exec', '-'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                # A command cannot have a space in its argument, and the path of the directory may.
                cwd=str(directory),
            )
            try:
                # A cell that is where it should be tells that this bgolly knows the commands and the rule.
                (point, state), *_ = grid.items()
                if self._ask(['load start.rle', self._get(point)]) != [state]:
                    raise GollyError('bgolly does not take commands as the one of Golly 5.1')
            except BaseException:
                self.close()
                raise

    @staticmethod
    def _get(point: Point) -> str:
        return f'get {point[0]} {point[1]}'

    def _ask(self, commands: list[str]) -> list[int]:
        """Give commands, and return the states of the cells that they ask for."""
        assert self._process.stdin and self._process.stdout
        # When it has stopped already, what it has written tells why.
        with contextlib.suppress(BrokenPipeError):
            self._process.stdin.write('\n'.join([*commands, self._get(self._END), '']))
            self._process.stdin.flush()
        states: list[int] = []
        lines: list[str] = []
        end = f'At {self._END[0]},{self._END[1]} -> '
        for line in self._process.stdout:
            # Its prompt has no end of a line, so it stands before an answer.
            answer = line.replace('bgolly> ', '')
            if answer.startswith(end):
                return states
            if found := re.match(r'At \S+ -> (\d+)', answer):
                states.append(int(found[1]))
            lines.append(answer)
        raise GollyError(f'bgolly has stopped: {"".join(lines).strip()}')

    def run(self, generations: int, heads: Iterable[Point], ask: Iterable[Point]) -> list[int]:
        """Go forward, make heads of some cells, and return the states of others."""
        commands = [f'step {generations}'] if generations else []
        # The command knows only the state 1, which is the one of a head.
        commands += [f'set {x} {y}' for x, y in heads]
        questions = [self._get(point) for point in ask]
        states = self._ask(commands + questions[: self._MOST])
        for start in range(self._MOST, len(questions), self._MOST):
            states += self._ask(questions[start : start + self._MOST])
        return states

    def close(self) -> None:
        # At the end of its input it stops by itself.
        self._process.communicate()


class Window:
    """The same in the window of Golly, where one can watch it. The window stays open at the end."""

    # Seconds until an answer. A script that is busy tells every now and then that it is alive.
    PATIENCE = 20
    # As many as in window.lua. The usual one is slow enough to follow the signals.
    SPEEDS = 10
    SPEED = 5

    def __init__(self, grid: Grid, name: str, speed: int = SPEED) -> None:
        # Golly has no input that a script could read, so both sides write to files, and each reads the one of the other.
        directory = self._directory = tempdir()
        self._gone = False
        x0, y0, _, _ = grid.bounds()
        pattern = to_rle(grid, colours=Colours.chosen())
        directory.child(f'{name}.rle').spew(f'#CXRLE Pos={x0},{y0}\n{pattern}', 'UTF-8')
        script = path(__file__).sibling('window.lua').slurp('UTF-8') or ''
        script = (
            script.replace('DIRECTORY', str(directory)).replace('PATTERN', f'{name}.rle').replace('START', str(speed))
        )
        directory.child('window.lua').spew(script, 'UTF-8')
        self._commands = open(str(directory.child('commands')), 'w', encoding='UTF-8')
        self._answers = open(str(directory.child('answers')), 'w+', encoding='UTF-8')
        try:
            open_golly([directory.child('window.lua')])
            rule = self._answer('ready')
            if rule != 'WireWorld':
                raise GollyError(f'Golly runs the pattern with the rule {rule}')
        except BaseException:
            self.close()
            raise

    def _answer(self, wanted: str) -> str:
        line, last = '', time.monotonic()
        while time.monotonic() - last < self.PATIENCE:
            more = self._answers.readline()
            line += more
            if not line.endswith('\n'):
                if not more:
                    time.sleep(0.001)
                continue
            kind, _, rest = line.strip().partition(' ')
            if kind == wanted:
                return rest
            if kind == 'closed':
                self._gone = True
                # This is all that Golly says when somebody has pressed Esc or closed the window.
                reason = '' if 'ABORT SCRIPT' in rest else f': {rest}'
                raise GollyError(f'the script in the window of Golly was stopped{reason}')
            line, last = '', time.monotonic()
        self._gone = True
        raise GollyError('Golly does not answer: is it still running?')

    def run(self, generations: int, heads: Iterable[Point], ask: Iterable[Point]) -> list[int]:
        """As the one of Session."""
        commands = [f'step {generations}'] if generations else []
        commands += [f'set {x} {y}' for x, y in heads]
        commands += [f'get {x} {y}' for x, y in ask]
        self._commands.write('\n'.join([*commands, 'end', '']))
        self._commands.flush()
        return [int(state) for state in self._answer('states').split()]

    def close(self) -> None:
        if self._commands.closed:
            return
        self._commands.write('quit\n')
        self._commands.close()
        if not self._gone:
            # The files have to be there until the script has read this.
            with contextlib.suppress(GollyError):
                self._answer('closed')
        self._answers.close()
        self._directory.remove_tree()
