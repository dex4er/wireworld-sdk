import contextlib
import io
import random
import re
import subprocess
import sys
import time
from collections.abc import Iterator
from typing import Any
from unittest import mock

from Pyjo.File import curfile, tempdir
from Pyjo.JSON import from_json
from Pyjo.Test import *

from wirematrix import Circuit
from wirematrix.cli import main
from wirematrix.font import picture
from wirematrix.golly import Window, find_bgolly
from wirematrix.library import Lamp, Nand, Nimply, SerialAdder, SerialComparator, SevenSegmentDecoder, Xor
from wirematrix.project import load_circuits
from wirematrix.stream import STREAM_ENGINES, Stream, StreamError, alone
from wirematrix.verify import Inputs, Outputs

EXAMPLE = curfile().dirname().sibling('example')
FULL_ADDER = EXAMPLE.child('basic', 'full-adder', 'circuit.py')
COUNTER = str(EXAMPLE.child('sequential', 'counter', 'circuit.py'))
# No test opens a window.
ENGINES = [engine for engine in STREAM_ENGINES if engine != 'golly' and (engine != 'bgolly' or find_bgolly())]


def example(*names: str, name: str | None = None) -> Circuit:
    circuits = load_circuits(EXAMPLE.child(*names))
    return next(circuit for circuit in circuits if name in (None, circuit.name))


def run(text: str, *args: str) -> tuple[int, str, str]:
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        with mock.patch('sys.stdin', io.StringIO(text)):
            code = main(['run', *args])
    return code, output.getvalue(), errors.getvalue()


def digits(number: int, count: int) -> list[bool]:
    return [bool(number >> i & 1) for i in range(count)]


def number(bits: list[bool]) -> int:
    return sum(bit << i for i, bit in enumerate(bits))


rng = random.Random(1)

for engine in ENGINES:
    with subtest(f'Engine {engine}'):
        a, b = rng.getrandbits(99), rng.getrandbits(99)
        slots: list[Inputs] = [{'A': x, 'B': y} for x, y in zip(digits(a, 100), digits(b, 100), strict=True)]
        for period in (4, 6):
            answers = list(Stream(alone(SerialAdder, period), period, engine).answers(slots))
            is_ok(number([answer['S'] for answer in answers]), a + b, f'a long number, each {period} generations')

        # Its clock goes on between the lines, and a pause is a pair of zeros, which takes the carry.
        flow = Stream(alone(SerialAdder), 12, engine)
        carried = [answer['S'] for answer in flow.answers([{'A': True, 'B': True}, {'A': False, 'B': False}])]
        is_deeply_ok(carried, [False, False], 'the carry does not wait for the next line')

        # The outputs of a slot come at different times, some of them after the ones of the next slots.
        adder = example('basic', 'full-adder', 'four_bits.py', name='Adder')
        flow = Stream(adder, engine=engine)
        ok(len(set(flow.variant.delay.values())) > 1 and flow.behind > 9, 'outputs with different delays')
        sums = [(rng.randrange(16), rng.randrange(16), rng.randrange(2)) for _ in range(40)]
        slots = [
            {f'A{i}': bit for i, bit in enumerate(digits(x, 4))}
            | {f'B{i}': bit for i, bit in enumerate(digits(y, 4))}
            | {'CarryIn': bool(c)}
            for x, y, c in sums
        ]
        names = ['S0', 'S1', 'S2', 'S3', 'Carry']
        answers = [number([answer[name] for name in names]) for answer in flow.answers(slots)]
        is_deeply_ok(answers, [x + y + c for x, y, c in sums], 'sums that overlap on their way')
        answers = [
            number([answer[name] for name in names])
            for answer in Stream(adder, engine=engine, wait=True).answers(slots[:5])
        ]
        is_deeply_ok(answers, [x + y + c for x, y, c in sums[:5]], 'and one by one')

with subtest('The engines agree'):
    for circuit, count in (
        (alone(Nand), 40),
        # Its variant for 4 has a port behind the edge.
        (alone(Nimply, 4), 40),
        (alone(SerialComparator), 100),
        (example('sequential', 'pseudo-random', 'circuit.py'), 40),
        (example('sequential', 'register', 'circuit.py'), 60),
    ):
        slots = [{name: rng.random() < 0.5 for name in circuit.input} for _ in range(count)]
        found = {engine: list(Stream(circuit, engine=engine).answers(slots)) for engine in ENGINES}
        ok(any(any(answer.values()) for answer in found['model']), f'{circuit.name} gives signals')
        for engine in ENGINES[1:]:
            is_deeply_ok(found[engine], found['model'], f'{circuit.name} in {engine}')

with subtest('When a slot is taken'):
    taken: list[int] = []

    def asked(count: int) -> Iterator[Inputs]:
        for i in range(count):
            taken.append(i)
            yield {'A': i % 3 == 0, 'B': False}

    for engine in ENGINES:
        flow = Stream(alone(Xor), engine=engine)
        for wait, behind in ((False, flow.behind), (True, 0)):
            flow = Stream(alone(Xor), engine=engine, wait=wait)
            is_ok(flow.behind, behind, 'lines behind')
            taken.clear()
            seen: list[tuple[int, Outputs]] = [(len(taken), answer) for answer in flow.answers(asked(9))]
            is_deeply_ok([n for n, _ in seen], [min(i + 1 + behind, 9) for i in range(9)], f'{engine}, wait={wait}')
            is_deeply_ok([out['Y'] for _, out in seen], [i % 3 == 0 for i in range(9)], 'answers')

with subtest('What is on the inputs at the start does not count'):
    circuit = alone(Xor)
    circuit.input['A'] = True
    for engine in ENGINES:
        is_deeply_ok(list(Stream(circuit, engine=engine).answers([{'A': False, 'B': False}])), [{'Y': False}], engine)
        circuit.input['A'] = True

with subtest('A single element'):
    is_deeply_ok(alone(Xor).element.variants[0].delay, {'Y': 4}, 'the pins add nothing')
    is_ok(Stream(alone(SevenSegmentDecoder)).variant.width > 100, True, 'one with many ports')

with subtest('Mistakes'):
    throws_ok(lambda: Stream(alone(Xor), 4), re.compile(r'Xor works with the period 5\+, not 4'), 'too fast')
    throws_ok(lambda: Stream(alone(Nand), 6), re.compile('a multiple of 4'), 'not in time with a clock')
    circuit = Circuit('Dark')
    circuit.add_input('A') >> circuit.add(Lamp).A
    throws_ok(lambda: Stream(circuit), StreamError, 'no output')

with subtest('wirematrix run'):
    code, output, errors = run('01\n1 1\n10\n00\n', 'SerialAdder')
    is_ok(code, 0, 'exit code')
    is_ok(output, '1\n0\n0\n1\n', '6 + 3, from the lowest bit')
    like_ok(errors, r'^note: A B -> S, \d+ lines later, a line is 4 generations\n$', 'the order of the digits')
    code, output, errors = run('000\n011\n111\n', str(FULL_ADDER), '--name', 'FullAdder', '--period', '6', '--wait')
    is_ok(output, '0 0\n0 1\n1 1\n', 'a circuit of a script')
    unlike_ok(errors, r'later', 'no line behind')
    is_ok(run('', 'Xor')[:2], (0, ''), 'nothing to do')

    code, output, errors = run('11\n1\n', 'Xor', '--wait')
    is_ok(code, 1, 'exit code of a wrong line')
    is_ok(output, '0\n', 'the lines before it')
    like_ok(errors, r"line 2: '1' is not a digit 0 or 1 for each of A, B", 'its number')
    like_ok(run('12\n', 'Xor')[2], r'line 1: ', 'another digit')
    like_ok(run('', str(FULL_ADDER))[2], r'choose one with --name: .*FullAdder, FullAdderFor4', 'several circuits')
    like_ok(run('', str(FULL_ADDER), '--name', 'Nope')[2], r'no Nope, there is', 'a wrong name')
    is_ok(run('', 'Xor', '--engine', 'nope')[0], 2, 'a wrong engine')
    is_ok(run('', 'Xor', 'Or')[0], 2, 'two files')
    with tempdir() as directory, mock.patch.dict('os.environ', BGOLLY=str(directory.child('missing'))):
        is_ok(run('01\n', 'Xor', '--engine', 'bgolly')[0], 1, 'no bgolly')

with subtest('A circuit without inputs'):
    code, output, errors = run('not read', COUNTER, '--until', '2000', '--json')
    is_ok(code, 0, 'exit code')
    is_ok(output, '{"Q":3}\n{"Q":4}\n{"Q":5}\n{"Q":6}\n', 'it counts without any lines')
    like_ok(errors, r'^note: Counter by itself -> Q of 8 bits, a line is 264 generations\n$', 'the note')
    for engine in ENGINES:
        is_ok(run('', COUNTER, '--until', '2000', '--json', '--engine', engine)[1], output, f'the same in {engine}')
    numbers = str(EXAMPLE.child('cpu', 'accumulator', 'circuit.py'))
    lines = run('', numbers, '--until', '2000', '--json', '--bits', '16')[1].splitlines()
    ok(len(lines) > 5, 'numbers bit after bit')

with subtest('wirematrix run --show'):
    clock = str(EXAMPLE.child('device', 'digital-clock', 'circuit.py'))
    code, output, errors = run('', clock, '--show', '--until', '6000')
    is_ok(code, 0, 'exit code')
    is_ok(output, '', 'a clock has no outputs')
    like_ok(
        errors, r'^note: DigitalClock by itself -> no outputs, a line is 6 generations\n       0  ', 'it starts at once'
    )
    like_ok(errors, r'(?s)SevenSegment 2 1 3 7, Pixel ● ●\n.*SevenSegment 2 1 3 8', 'and goes on without any lines')
    times = [int(line.split()[0]) for line in errors.splitlines()[1:]]
    ok(times == sorted(set(times)) and times[-1] <= 6000, 'until the generation that is given')

    gate = str(EXAMPLE.child('basic', 'xor', 'circuit.py'))
    given = '01\n11\n10\n00\n'
    code, output, errors = run(given, gate, '--show')
    is_ok(output, run(given, gate)[1], 'the standard output is the same')
    like_ok(errors, r'Alarm ○ ○ ○\n(?s:.*)Alarm ● ● ●\n$', 'the lamps are on the standard error')
    ok('Alarm' not in run(given, gate)[2], 'only when asked')

    def shown(*args: str) -> list[dict[str, Any]]:
        return [from_json(line) for line in run('', *args, '--show', '--json')[2].splitlines()[1:]]

    lines = shown(clock, '--until', '3000')
    is_deeply_ok([line['time'] for line in lines], [time for time in times if time <= 3000], 'the same times as JSON')
    simulation = example('device', 'digital-clock', 'circuit.py').simulate()
    simulation.run(lines[-1]['time'])
    is_deeply_ok(lines[-1]['shows'], simulation.shows, 'with the names of the simulation')
    ticker = shown(str(EXAMPLE.child('device', 'ticker', 'circuit.py')), '--until', '4900')
    is_deeply_ok(
        [*ticker[-1]['shows'].values()],
        [[[*row] for row in picture(letter)] for letter in 'ELLO W'],
        'pictures as rows of pixels',
    )

    before = time.monotonic()
    run('', clock, '--show', '--until', '600', '--rate', '1000')
    ok(time.monotonic() - before >= 0.59, 'not faster than asked')

    code, output, errors = run('', COUNTER, '--show', '--until', '1500', '--period', '264')
    ok(output.splitlines(), 'a circuit without inputs has outputs as well')
    ok(int(errors.splitlines()[-1].split()[0]) <= 1500, 'and ends in time')

    for message, *args in (
        ('only the engine model', gate, '--show', '--engine', 'wireworld'),
        ('--until is for a circuit without inputs', gate, '--until', '9'),
        ('at least 1 generation', gate, '--rate', '0'),
        ('has --speed', gate, '--rate', '9', '--engine', 'golly'),
        ('no output, but --show', clock),
    ):
        code, _, errors = run('', *args)
        ok(code != 0, 'exit code')
        like_ok(errors, re.escape(message), message)

with subtest('Ctrl+C'):
    for name in ('load_subjects', 'write_shows'):
        with mock.patch(f'wirematrix.cli.{name}', side_effect=KeyboardInterrupt):
            code, _, errors = run('', COUNTER, '--show')
        is_ok(code, 130, f'exit code, in {name}')
        ok('Traceback' not in errors, 'without a traceback')

with subtest('wirematrix run --json'):
    adder = (str(EXAMPLE.child('basic', 'full-adder', 'four_bits.py')), '--name', 'Adder', '--json')
    code, output, errors = run('{"A": 7, "B": 5}\n{"CarryIn": true, "B": 15}\n{}\n', *adder)
    is_ok(code, 0, 'exit code')
    is_ok(output, '{"S":12,"Carry":0}\n{"S":0,"Carry":1}\n{"S":0,"Carry":0}\n', 'numbers on several wires')
    like_ok(errors, r'^note: CarryIn, A of 4 bits, B of 4 bits -> S of 4 bits, Carry, ', 'what the numbers are')
    for text, message in (
        ('{"A": 16}', 'line 2: A is a number from 0 to 15, not 16'),
        ('[1]', r'line 2: \[1\] is not an object'),
        ('', 'line 2: Malformed JSON'),
    ):
        code, _, errors = run(f'{{}}\n{text}\n', *adder)
        is_ok(code, 1, 'exit code of a mistake')
        like_ok(errors, message, message)

    numbers = [(1234, 5678), (32767, 1), (1, 2), (0, 0), (40000, 25535)]
    text = ''.join(f'{{"A": {a}, "B": {b}}}\n' for a, b in numbers)
    sums = ''.join(f'{{"S":{a + b}}}\n' for a, b in numbers)
    for engine in ENGINES:
        for wait in ([], ['--wait']):
            _, output, errors = run(text, 'SerialAdder', '--json', '--bits', '16', '--engine', engine, *wait)
            is_ok(output, sums, f'numbers bit after bit in {engine} {" ".join(wait)}')
            like_ok(errors, 'a line is' if wait else '1 line later', 'the note')
    flow = Stream(alone(SerialAdder), wait=True, together=16)
    bits: list[int] = []

    def ones() -> Iterator[Inputs]:
        for i in range(48):
            bits.append(i)
            yield {'A': True, 'B': False}

    seen_at = [len(bits) for _ in flow.answers(ones())]
    is_deeply_ok(seen_at[15::16], [16, 32, 48], 'the answer to a number is complete before the next one')

    like_ok(run('', 'Xor', '--bits', '3')[2], 'need --json', 'bits of what')

# A program that does what window.lua does in Golly, without a window. MODE makes it stop on the way.
GOLLY = """#!{python}
import os, sys, time
from pathlib import Path
from wirematrix import Grid
from wirematrix.golly import from_rle

directory = Path(sys.argv[1]).parent
mode = os.environ.get('MODE')
if mode == 'missing':
    sys.exit()
text = next(directory.glob('*.rle')).read_text()
x0, y0 = map(int, text.split('Pos=')[1].split()[0].split(','))
grid = from_rle(text).map(lambda p: (p[0] + x0, p[1] + y0))
script = (directory / 'window.lua').read_text()
assert f'[[{{directory}}]]' in script and '[[SerialAdder.rle]]' in script
assert f"[[{{os.environ.get('SPEED', '5')}}]]" in script
commands, answers = open(directory / 'commands'), open(directory / 'answers', 'a', buffering=1)
print('ready', 'Life' if mode == 'rule' else 'WireWorld', file=answers)
states, batches, line = [], 0, ''
while True:
    line += commands.readline()
    if not line.endswith('\\n'):
        time.sleep(0.001)
        continue
    verb, *numbers = line.split()
    line = ''
    numbers = [*map(int, numbers)]
    if verb == 'step':
        print('alive', file=answers)
        grid = grid.run(*numbers)
    elif verb == 'set':
        grid[tuple(numbers)] = 1
    elif verb == 'get':
        states.append(grid[tuple(numbers)])
    elif verb == 'end':
        batches += 1
        if mode == 'escape' and batches > 9:
            print('closed GOLLY: ABORT SCRIPT', file=answers)
            sys.exit()
        if mode == 'error' and batches > 9:
            print('closed a mistake', file=answers)
            sys.exit()
        if mode == 'dead' and batches > 9:
            sys.exit()
        print('states', *states, file=answers)
        states = []
    elif verb == 'quit':
        print('closed ', file=answers)
        sys.exit()
"""

with subtest('In the window of Golly'), tempdir() as directory:
    program = directory.child('golly').spew(GOLLY.format(python=sys.executable), 'UTF-8')
    program.chmod(0o755)
    with mock.patch.dict('os.environ', GOLLY=str(program)):
        text = '{"A": 1234, "B": 5678}\n{"A": 3, "B": 4}\n'
        code, output, errors = run(text, 'SerialAdder', '--json', '--bits', '16', '--engine', 'golly')
        is_ok(code, 0, 'exit code')
        is_ok(output, '{"S":6912}\n{"S":7}\n', 'the answers come from there')
        with mock.patch.dict('os.environ', SPEED='9'):
            code, output, errors = run(
                text, 'SerialAdder', '--json', '--bits', '16', '--engine', 'golly', '--speed', '9'
            )
        is_deeply_ok((code, output), (0, '{"S":6912}\n{"S":7}\n'), 'another speed')
        for engine, speed, message in (
            ('golly', '0', 'from 1 to 10, not 0'),
            ('golly', '11', 'from 1 to 10, not 11'),
            ('bgolly', '5', 'only the engine golly has a speed, not bgolly'),
        ):
            code, output, errors = run('01\n', 'Xor', '--engine', engine, '--speed', speed)
            is_ok(code, 1, f'exit code, {engine} {speed}')
            like_ok(errors, message, message)
        for mode, message in (
            ('rule', 'with the rule Life'),
            ('escape', r'was stopped\n$'),
            ('error', 'was stopped: a mistake'),
            ('dead', 'is it still running'),
            ('missing', 'is it still running'),
        ):
            with mock.patch.dict('os.environ', MODE=mode), mock.patch.object(Window, 'PATIENCE', 2):
                code, output, errors = run(text, 'SerialAdder', '--json', '--bits', '16', '--engine', 'golly')
            is_ok(code, 1, f'exit code, {mode}')
            like_ok(errors, message, message)

with subtest('In a pipe'):
    script = 'import sys; from wirematrix.cli import main; sys.exit(main())'
    command = [sys.executable, '-c', script, 'run', 'Xor']
    for engine in ENGINES:
        pipe = subprocess.PIPE
        with subprocess.Popen(
            [*command, '--engine', engine, '--wait'], stdin=pipe, stdout=pipe, stderr=pipe, text=True
        ) as process:
            assert process.stdin and process.stdout and process.stderr
            for line, answer in (('01', '1'), ('11', '0'), ('10', '1')):
                process.stdin.write(f'{line}\n')
                process.stdin.flush()
                is_ok(process.stdout.readline(), f'{answer}\n', f'{line} in {engine}, while the pipe is open')
            # The reader goes away, as head does.
            process.stdout.close()
            with contextlib.suppress(BrokenPipeError):
                process.stdin.write('01\n' * 9)
                process.stdin.close()
            is_ok(process.wait(), 0, 'exit code without a reader')
            is_ok(process.stderr.read().count('\n'), 1, 'and no complaint')

done_testing()
