"""The scripts of the examples with options for what they work on."""

import contextlib
import io
import re
import sys
from unittest import mock

from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wirematrix.golly import find_bgolly
from wirematrix.project import load_module, run_script

EXAMPLES = curfile().dirname().sibling('example')


def run(script: str, *args: str) -> tuple[str, list[str]]:
    """What a script prints, and the names of the circuits that it leaves for wirematrix open."""
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        circuits = run_script(EXAMPLES.child(*script.split('/')), list(args))
    return output.getvalue(), [circuit.name for circuit in circuits]


def refused(script: str, *args: str) -> None:
    def call() -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            run(script, *args)

    throws_ok(call, SystemExit, f'{script} {" ".join(args)}')


with subtest('The speed of the window'):
    # Refused before a window is opened.
    for script in (
        'device/dice/throw.py',
        'basic/full-adder/calculator.py',
        'network/one-wire/talk.py',
        'sequential/pseudo-random/draw.py',
        'cpu/ram/store.py',
        'device/ticker/news.py',
    ):
        for options in (('--speed', '8'), ('--engine', 'golly', '--speed', '11')):
            with mock.patch('sys.stdin', io.StringIO('1+1\n')):
                refused(script, *options)
    for script, operation in (('cpu/arithmetic/arithmetic.py', 'sub'), ('cpu/bitwise/bitwise.py', 'xor')):
        for options in (('--speed', '8'), ('--engine', 'golly', '--speed', '11')):
            with mock.patch('sys.stdin', io.StringIO('1 1\n')):
                refused(script, *options, operation)

with subtest('accumulator'):
    script = 'cpu/accumulator/circuit.py'
    like_ok(run(script)[0], r'^0 3 6 9 12 15 2 ', 'the default')
    like_ok(run(script, '--step', '5')[0], r'^0 5 10 15 4 ', 'another number')
    like_ok(run(script, '--step', '-1')[0], r'^0 15 14 13 ', 'counting down')
    like_ok(run(script, '--step', '1000', '--bits', '15')[0], r'^0 1000 2000 .* 16000$', 'more bits')
    refused(script, '--step', 'x')
    refused(script, '--bits', '16')
    refused(script, '5')

with subtest('adding-machine'):
    script = 'device/adding-machine/circuit.py'
    like_ok(run(script)[0], r'^0 3 6 9 C F 2 5 8 B E 1 4 7 A D 0$', 'the default')
    output, names = run(script, '--step', '1')
    like_ok(output, r'^0 1 2 3 4 5 6 7 8 9 A ', 'another number')
    is_deeply_ok(names, ['AddingMachine'], 'a single circuit is left')
    refused(script, '--step', 'x')
    refused(script, '3')

with subtest('addition'):
    script = 'device/addition/circuit.py'
    output, names = run(script, '--sums', 'a+5 1+1')
    like_ok(output, r'^A \+ 5 = F\n1 \+ 1 = 2\n0 \+ 0 = 0\n', 'other sums')
    is_deeply_ok(names, ['Addition'], 'a single circuit is left')
    refused(script, '--sums', '8+8')
    refused(script, '--sums', '1+2+3')
    refused(script, '1+2')

with subtest('digital-clock'):
    script = 'device/digital-clock/circuit.py'
    is_deeply_ok(run(script, '--time', '7:05')[1], ['DigitalClock'], 'another time')
    refused(script, '--time', '24:00')
    refused(script, '7:05')
    is_deeply_ok(run(script)[1], ['DigitalClock'], 'the time of the computer')
    script = 'device/digital-clock/seconds.py'
    is_deeply_ok(run(script, '--time', '7:05:09')[1], ['SecondsClock'], 'with seconds')
    refused(script, '--time', '7:05')
    refused(script, '--time', '7:05:60')
    is_deeply_ok(run(script)[1], ['SecondsClock'], 'the time of the computer')

with subtest('inception'):
    script = 'device/inception/row.py'
    like_ok(run(script)[0], r'\n 312    4   \. \. \. \. #   \. \. \. \. #\n', 'the default')
    output = run(script, '--heads', '1,5')[0]
    readme = EXAMPLES.child('device', 'inception', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```' in readme, 'two electrons, as in the README')
    refused(script, '--heads', '6')
    refused(script, '--heads', '1,1')
    refused(script, '--heads', '')
    refused(script, '5')
    like_ok(run('device/inception/loop.py')[0], r'\n 312    4   # \. \. \.   # \. \. \.\n', 'a loop')
    script = 'device/inception/junction.py'
    for heads in ('1,2', '1,2,3'):
        ok(f'```text\n{run(script, "--heads", heads)[0]}```' in readme, f'electrons from {heads}, as in the README')
    refused(script, '--heads', '5')
    refused(script, '--heads', '2,2')
    script = 'device/inception/inverter.py'
    ok(f'```text\n{run(script)[0]}```' in readme, 'a gate, as in the README')
    isnt_ok(run(script, '--bits', '01')[0], run(script)[0], 'other bits')
    for bits in ('', '2', '101'):
        refused(script, '--bits', bits)

with subtest('message'):
    script = 'device/message/circuit.py'
    is_deeply_ok(run(script, '--text', 'c0ffee')[1], ['Message'], 'a single circuit is left')
    refused(script, '--text', 'HELLO')
    refused(script, '--text', 'DEADC0DE0')
    refused(script, '--text', '')
    refused(script, 'CAFE')

with subtest('serial-adder'):
    script = 'sequential/serial-adder/circuit.py'
    output, names = run(script, '-a', '7', '-b', '15')
    like_ok(output, r'S       1 0 1 1 0   22', 'the sum')
    is_deeply_ok(names, ['SerialAdder'], 'a single circuit is left')
    refused(script, '-a', '16')
    refused(script, '-b', '-1')

with subtest('comparator'):
    script = 'cpu/comparator/circuit.py'
    output, names = run(script, '-a', '200', '-b', '255,7,200')
    is_deeply_ok(names, ['Comparator'], 'other numbers')
    is_ok(output, 'A = 200, B = 255: A < B\nA = 200, B =   7: A > B\nA = 200, B = 200: A = B\n', 'the answers')
    refused(script, '-a', '256')
    refused(script, '-b', '1,2,3,4,5')
    refused(script, '-b', '1,,2')
    refused(script, '-b', '-1')
    script = 'cpu/comparator/one_bit.py'
    is_deeply_ok(run(script, '-b', '1'), ('A = 0, B = 1: A < B\n', ['OneBit']), 'only the given bits')
    refused(script, '-a', '2')
    script = 'cpu/comparator/four_bits.py'
    is_deeply_ok(
        run(script, '-a', '9', '-b', '6'), ('A =  9, B =  6: A > B\n', ['Link', 'FourBits']), 'the given numbers'
    )
    refused(script, '-a', '16')
    refused(script, '-b', '-1')
    output, _ = run('cpu/comparator/compare.py')
    text = EXAMPLES.child('cpu', 'comparator', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the comparison in the README is the one of the script')

with subtest('one-wire'):
    script = 'network/one-wire/circuit.py'
    output, names = run(script)
    text = EXAMPLES.child('network', 'one-wire', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the letters in the README are the ones of the script')
    is_deeply_ok(names, ['OneWire'], 'the circuit')
    is_deeply_ok([line[0] for line in run(script, '-l', 'unit')[0].splitlines()], [*'UNIT'], 'other letters')
    refused(script, '-l', 'ABCD')
    refused(script, '-l', 'TEA')
    for engine in ('model', 'wireworld', 'bgolly'):
        if engine == 'bgolly' and not find_bgolly():
            continue
        lines = 'Hello | Hi! | How are you? | SOS\n\n|||Tak\n1|2|3|4|5\nŁódź\n'
        with mock.patch('sys.stdin', io.StringIO(lines)), contextlib.redirect_stderr(io.StringIO()):
            output, _ = run('network/one-wire/talk.py', '--engine', engine)
        expected = ['Hello', 'Hi!', 'How are you?', 'SOS', '', '', '', 'Tak', 'Łódź', '', '', '']
        is_ok(output, ''.join(f'{i % 4}: {text}\n' for i, text in enumerate(expected)), f'texts in {engine}')
    refused('network/one-wire/talk.py', 'Hello')
    with mock.patch.dict('os.environ', BGOLLY=sys.executable), mock.patch('sys.stdin', io.StringIO('7 5\n')):
        refused('network/one-wire/talk.py', '--engine', 'bgolly')

with subtest('arithmetic'):
    script = 'cpu/arithmetic/circuit.py'
    output, _ = run(script)
    text = EXAMPLES.child('cpu', 'arithmetic', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the answers in the README')
    like_ok(run(script, '-a', '100', '-b', '200')[0], r'\nA - B +0 10011100 +-100\n', 'other numbers')
    refused(script, '-b', '-1')
    script = 'cpu/arithmetic/arithmetic.py'
    for operation, answers in (('add', '19\n0x10\n'), ('SUB', '-7\n0xe\n')):
        lines = '6 13\n\n1\n256 1\nx y\n1 2 3\n0xf 1\n'
        with mock.patch('sys.stdin', io.StringIO(lines)), contextlib.redirect_stderr(io.StringIO()):
            is_ok(run(script, operation)[0], answers, f'{operation} as a filter')
    refused(script)
    refused(script, 'and')

with subtest('ping'):
    script = 'network/ping/circuit.py'
    output, _ = run(script)
    text = EXAMPLES.child('network', 'ping', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the messages in the README')
    like_ok(run(script, '--identifier', '0xfefe')[0], r'\nreply +0000 0100 +fefe +0001\n', 'another identifier')
    refused(script, '--sequence', '65536')
    refused(script, '--identifier', 'x')
    refused('network/ping/pong.py', 'Hello')
    refused('network/ping/pong.py', '--listen', 'here')
    refused('network/ping/pong.py', '--listen', '7777', '--speed', '8')

with subtest('udp-echo'):
    script = 'network/udp-echo/circuit.py'
    output, _ = run(script)
    text = EXAMPLES.child('network', 'udp-echo', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the packets in the README')
    other, _ = run(script, '--client', '192.168.1.20:5000', '--data', 'WireWrld')
    like_ok(other, r'\nreply +10\.7\.0\.2:7 +192\.168\.1\.20:5000 +WireWrld\n', 'another client')
    refused(script, '--data', '123456789')
    refused(script, '--client', '10.7.0.1')
    refused(script, '--client', '10.7.0.1:65536')
    refused(script, '--client', '10.7.0.256:1')
    refused('network/udp-echo/server.py', 'Hello')
    refused('network/udp-echo/server.py', '--listen', 'here')

with subtest('bitwise'):
    script = 'cpu/bitwise/circuit.py'
    output, _ = run(script)
    text = EXAMPLES.child('cpu', 'bitwise', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the answers in the README')
    like_ok(run(script, '-a', '202', '-b', '15')[0], r'\nAnd +00001010 +10\n', 'other numbers')
    refused(script, '-a', '256')
    script = 'cpu/bitwise/bitwise.py'
    for operation, lines, answers in (
        ('and', '12 10\n\n1\n256 1\nx y\n0xca 15\n', '8\n0x0a\n'),
        ('not', '8\n1 2\n', '247\n'),
        ('NAND', '12 10', '247\n'),
    ):
        with mock.patch('sys.stdin', io.StringIO(lines)), contextlib.redirect_stderr(io.StringIO()):
            is_ok(run(script, operation)[0], answers, f'{operation} as a filter')
    refused(script)
    refused(script, 'plus')
    refused(script, 'and', 'or')

with subtest('multiplexer'):
    script = 'basic/multiplexer/circuit.py'
    is_deeply_ok(run(script, '-c', '3,1'), ('D3  ####....\nD1  #.#.....\n', ['Multiplexer']), 'other lighthouses')
    refused(script, '-c', '4')
    refused(script, '-c', '0,1,2,3,0')
    refused(script, '-c', '0,,1')
    script = 'basic/multiplexer/textbook.py'
    is_deeply_ok(run(script, '-b', '1', '-s', '1'), ('S = 1, A = 0, B = 1: 1\n', ['Textbook']), 'only the given bits')
    refused(script, '-s', '2')
    script = 'basic/multiplexer/four_inputs.py'
    output, names = run(script, '-d', '4', '-s', '2')
    is_ok(output, 'D3 to D0 are 0100\nS = 2: Gates 1, Tree 1\n', 'the given input')
    is_deeply_ok(names, ['Gates', 'Tree'], 'both circuits')
    refused(script, '-d', '16')
    refused(script, '-s', '4')
    output, _ = run('basic/multiplexer/compare.py')
    text = EXAMPLES.child('basic', 'multiplexer', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the comparison in the README is the one of the script')

with subtest('dice'):
    script = 'device/dice/throw.py'
    with mock.patch('sys.stdin', io.StringIO('0\n1\nx\n100\n 5\n\n')), contextlib.redirect_stderr(io.StringIO()):
        output, _ = run(script)
    like_ok(output, r'^2\n6\n2\n[1-6]\n$', 'the faces, the last one by the time')
    refused(script, '6')
    refused(script, '--engine', 'hand')

with subtest('pseudo-random'):
    script = 'sequential/pseudo-random/draw.py'
    with mock.patch('sys.stdin', io.StringIO('\n\n6\n0\n16\nx\n6\n')), contextlib.redirect_stderr(io.StringIO()):
        is_ok(run(script)[0], '12\n13\n5\n2\n', 'numbers of any size and up to 6')
    refused(script, '6')

with subtest('mov'):
    script = 'cpu/mov/circuit.py'
    output, names = run(script)
    text = EXAMPLES.child('cpu', 'mov', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the numbers in the README')
    is_deeply_ok(names, ['Mov'], 'a single circuit is left')
    like_ok(
        run(script, '-p', 'mov a,7; MOV B , A;')[0],
        r'^MOV A,7   B = 0\n(MOV B,A   B = 7\n){7}$',
        'other orders',
    )
    for orders in ('', 'MOV A,16', 'MOV A,B', 'MOV C,1', 'MOV A,1;;MOV B,A', ';'.join(['MOV B,A'] * 9)):
        refused(script, '-p', orders)
    refused(script, 'MOV A,5')

with subtest('add'):
    script = 'cpu/add/circuit.py'
    output, names = run(script)
    text = EXAMPLES.child('cpu', 'add', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the numbers in the README')
    is_deeply_ok(names, ['Add'], 'a single circuit is left')
    like_ok(
        run(script, '-p', 'mov a,7; MOV B , A; add b,a;')[0],
        r'^MOV A,7  B = 0\nMOV B,A  B = 7\nADD B,A  B = 14\nADD B,A  B = 5\nADD B,A  B = 12\nADD B,A  B = 3\nADD B,A  B = 10\nADD B,A  B = 1\n$',
        'other orders',
    )
    for orders in ('', 'MOV A,16', 'ADD A,B', 'ADD B,1', 'ADD A,1;;MOV B,A', ';'.join(['ADD B,A'] * 9)):
        refused(script, '-p', orders)
    refused(script, 'MOV A,5')

with subtest('program'):
    script = 'cpu/program/circuit.py'
    output, names = run(script)
    text = EXAMPLES.child('cpu', 'program', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the numbers in the README')
    is_deeply_ok(names, ['Program'], 'a single circuit is left')
    like_ok(
        run(script, '-p', 'mov a,9; MOV B , A; nop; jmp 0;')[0],
        r'^0  0011001  MOV A,9   B = 0\n1  0100000  MOV B,A   B = 9\n2  0000000  NOP       B = 9\n3  1000000  JMP 0     B = 9\n0 ',
        'another program',
    )
    for orders in ('', 'MOV A,16', 'MOV A,B', 'MOV C,1', 'JMP 1', 'NOP;;MOV B,A', ';'.join(['NOP'] * 9)):
        refused(script, '-p', orders)
    refused(script, 'MOV A,5')

with subtest('ram'):
    script = 'cpu/ram/circuit.py'
    output, _ = run(script)
    text = EXAMPLES.child('cpu', 'ram', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the numbers in the README')
    like_ok(
        run(script, '-p', '0=1,0,0=7,0')[0],
        r'^cell 0 gets 1\ncell 0 has 1\ncell 0 gets 7\n(cell 0 has 7\n){5}$',
        'other orders',
    )
    for orders in ('4', '0=16', '', '0;1', '0,1,2,3,0,1,2,3,0'):
        refused(script, '-p', orders)
    script = 'cpu/ram/store.py'
    with mock.patch('sys.stdin', io.StringIO('2=13\n 2 \n4\nx\n2 = 7\n2\n')), contextlib.redirect_stderr(io.StringIO()):
        is_ok(run(script)[0], '0\n13\n13\n7\n', 'numbers put aside and found again')
    refused(script, '2=13')

with subtest('sign'):
    script = 'device/sign/circuit.py'
    is_deeply_ok(run(script, '--first', 'OPEN', '--second', 'CLOSED')[1], ['Sign'], 'other words')
    is_deeply_ok(run(script, '--first', 'A', '--second', ' ')[1], ['Sign'], 'a letter that blinks')
    refused(script, '--first', '')
    refused(script, '--second', 'x' * 9)
    refused(script, '--second', 'Zażółć')

with subtest('text'):
    for script, name in (('device/text/circuit.py', 'Text'), ('device/text/period4.py', 'TextFor4')):
        is_deeply_ok(run(script, '--text', 'What?')[1], [name], 'another text')
        is_deeply_ok(run(script, '--text', ' ')[1], [name], 'nothing but a space')
        refused(script, '--text', '')
        refused(script, '--text', 'x' * 17)
        refused(script, '--text', 'Zażółć')

with subtest('ticker'):
    script = 'device/ticker/circuit.py'
    is_deeply_ok(run(script, '--text', 'To be or not...')[1], ['Ticker'], 'another text')
    refused(script, '--text', '')
    refused(script, '--text', 'x' * 17)
    refused(script, '--text', 'ABCDEFGHIJKLMNOP')
    refused(script, '--text', 'Zażółć')
    script = 'device/ticker/news.py'
    with mock.patch('sys.stdin', io.StringIO('Hello\nz\nWORLD!\n')), contextlib.redirect_stderr(io.StringIO()):
        is_ok(run(script)[0], '\nHELLO\nWORLD!\n', 'what leaves the row')
    refused(script, '--letters', 'ABCDEFGHIJKLMNOP')
    refused(script, '--letters', '')

with subtest('half-adder'):
    script = 'basic/half-adder/circuit.py'
    output, names = run(script, '-a', '1', 'HalfAdder')
    is_ok(output.splitlines()[1:], ['  1 + 0 = 01'], 'only the given bits')
    is_deeply_ok(names, ['HalfAdder'], 'only the named circuit')
    is_ok(len(run(script, 'HalfAdder')[0].splitlines()), 5, 'the whole table without them')
    refused(script, '-a', '2')

with subtest('full-adder'):
    script = 'basic/full-adder/circuit.py'
    output, _ = run(script, '-a', '1', '--carry-in', '1', 'FullAdder')
    is_ok(output.splitlines()[1:], ['  1 + 0 + 1 = 10'], 'only the given bits')
    script = 'basic/full-adder/four_bits.py'
    output, _ = run(script, '-a', '6', '-b', '7', 'Adder')
    is_ok(output.splitlines()[1:], ['   6 +  7 = 13'], 'only the given numbers')
    refused(script, '-a', '16')
    for engine in ('model', 'wireworld', 'bgolly'):
        if engine == 'bgolly' and not find_bgolly():
            continue
        with (
            mock.patch('sys.stdin', io.StringIO('7 5\n9+9\n12+3\n 0 + 3\n')),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            output, _ = run('basic/full-adder/calculator.py', '--engine', engine)
        is_ok(output, '7 + 5 = 12\n9 + 9 = 18\n0 + 3 = 3\n', f'the calculator in {engine}')
    refused('basic/full-adder/calculator.py', '7', '5')
    with mock.patch.dict('os.environ', BGOLLY=sys.executable), mock.patch('sys.stdin', io.StringIO('7 5\n')):
        refused('basic/full-adder/calculator.py', '--engine', 'bgolly')
    shape = load_module(EXAMPLES.child(*script.split('/'))).adder('Calculator', lamps=False).element.variants[0]
    text = EXAMPLES.child('basic', 'full-adder', 'README.md').slurp('UTF-8') or ''
    ok(f'all the {len(shape.cells)} cells of the adder' in text, 'its cells in the README')
    ok(re.search(rf'`S0` {shape.delay["S0"]} generations\s+later', text), 'when the first bit comes')
    ok(re.search(rf'after {shape.delay["Carry"]}\.', text), 'when the last one comes')
    script = 'basic/full-adder/lookahead.py'
    output, names = run(script, '-a', '6', '-b', '7', 'Lookahead')
    is_ok(output.splitlines()[1:], ['   6 +  7 = 13'], 'the same with lookahead')
    is_deeply_ok(names, ['Lookahead'], 'only the named circuit')
    script = 'basic/full-adder/nor.py'
    output, _ = run(script, '-a', '1', '--carry-in', '1', 'NorFullAdder')
    is_ok(output.splitlines()[1:], ['  1 + 0 + 1 = 10'], 'the same of NOR gates')
    output, _ = run('basic/full-adder/compare.py')
    text = EXAMPLES.child('basic', 'full-adder', 'README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output}```\n' in text, 'the comparison in the README is the one of the script')

with subtest('xor'), tempdir() as directory, contextlib.chdir(directory):
    script = 'basic/xor/circuit.py'
    like_ok(run(script)[0], r'Y gets a signal in the generation 76', 'the default')
    like_ok(run(script, '-b', '1')[0], r'Y gets no signal', 'the same signals')
    refused(script, '-a', '2')

with subtest('flip-flop'):
    script = 'sequential/flip-flop/circuit.py'
    output, _ = run(script, '-s', '.#....#', '-r', '....#', 'FlipFlopFor6')
    is_ok(output.splitlines()[1:], ['  S .#....#', '  R ....#..', '  Q .###..#'], 'other signals')
    refused(script, '-s', '01')

with subtest('register'):
    script = 'sequential/register/circuit.py'
    output, _ = run(script, '--data', '2718281828', '--clock', '..#...#')
    is_ok(output.splitlines()[1:], ['  D 2718281828', '  C ..#...#...', '  Q 0001111111'], 'other digits')
    refused(script, '--data', 'abc')

done_testing()
