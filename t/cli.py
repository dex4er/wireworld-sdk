import contextlib
import io
import os
import re
import time
from unittest import mock

from Pyjo.File import File, curfile, tempdir
from Pyjo.Test import *

from wirematrix import HEAD, Entity
from wirematrix.cli import main
from wirematrix.golly import find_bgolly, read_pattern
from wirematrix.library import Xor
from wirematrix.project import load_circuits, load_subjects
from wirematrix.render import render_entity

GATES = curfile().dirname().sibling('src', 'wirematrix', 'library', 'basic', 'gates.py')
CIRCUIT = curfile().dirname().sibling('example', 'basic', 'xor', 'circuit.py')
xor = Entity(Xor).element.variants[0]


def run(*args: str | File) -> tuple[int, str]:
    output = io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        code = main([str(arg) for arg in args])
    return code, output.getvalue()


with subtest('run the example'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    with tempdir() as directory, contextlib.chdir(directory):
        code, output = run('run', CIRCUIT)
    is_ok(code, 0, 'exit code')
    like_ok(output, r'Y gets a signal in the generation 76', 'the script itself runs')
    like_ok(output, r'ok    XorWires: 77x40 cells, Y after 76 generations', 'summary')

with subtest('run'), tempdir() as directory:

    def script(text: str) -> File:
        return directory.child('script.py').spew(text, 'UTF-8')

    text = 'from wirematrix import Circuit\nfrom wirematrix.library import Xor\n'
    text += "import sys\nprint(sys.argv[1:])\ncircuit = Circuit('Bad')\n"
    code, output = run('run', script(text + 'circuit.add(Xor)\n'), '--help', 'x')
    is_ok(code, 1, 'exit code of a circuit that does not compile')
    like_ok(output, r'FAIL .*not connected: Xor.A, Xor.B', 'its error')
    like_ok(output, r"\['--help', 'x'\]", 'arguments of the script')

    code, output = run('run', script('a = 1\nb = a / 0\n'))
    is_ok(code, 1, 'exit code of a mistake in the script')
    like_ok(output, r'line 2', 'place of the mistake')
    is_ok(run('run')[0], 2, 'usage without a script')
    is_ok(run('run', 'nope.py')[0], 1, 'missing script')

with subtest('run --open'), tempdir() as directory, contextlib.chdir(directory):
    golly = directory.child('golly').spew('#!/bin/sh\necho "$@" > "$0.tmp" && mv "$0.tmp" "$0.log"\n', 'UTF-8')
    golly.chmod(0o755)
    text = 'import sys\nfrom wirematrix import Circuit\nprint(sys.argv[1:])\n'
    wire = "circuit = Circuit('Wire')\ncircuit.add_input('A') >> circuit.add_output('Y')\n"
    source = directory.child('script.py').spew(text + wire, 'UTF-8')
    with mock.patch.dict(os.environ, GOLLY=str(golly)):
        code, output = run('run', '--open', source, '--open')
        is_ok(code, 0, 'exit code')
        like_ok(output, r"\['--open'\]", 'an option after the script belongs to it')
        log = directory.child('golly.log')
        for _ in range(100):
            if log.exists:
                break
            time.sleep(0.05)
        like_ok(log.slurp('UTF-8') or '', r'^/.*build/Wire\.rle$', 'Golly gets the file')
        ok(len(read_pattern('build/Wire.rle')) > 0, 'which is a pattern')

        code, output = run('run', '--open', directory.child('empty.py').spew(text, 'UTF-8'))
        is_ok(code, 1, 'exit code without circuits')
        like_ok(output, r'nothing to open', 'message')

        more = wire.replace('circuit', 'other').replace("'Wire'", "'Other'")
        several = directory.child('several.py').spew(text + wire + more, 'UTF-8')
        code, output = run('run', '--open', several)
        is_ok(code, 0, 'exit code with several circuits')
        like_ok(output, r'note: Golly shows only Other, .*--name', 'a hint')
        directory.child('build', 'Other.rle').remove()
        code, output = run('run', '--open', '--name', 'Wire', several)
        is_ok(code, 0, 'exit code with a name')
        like_ok(output, r'(?s)ok    Wire: (?!.*Other|.*note:)', 'only the circuit of this name')
        ok(not directory.child('build', 'Other.rle').exists, 'no file of the other one')
        code, output = run('run', '--name', 'Nope', several)
        is_ok(code, 1, 'exit code with a wrong name')
        like_ok(output, r'no circuit Nope, there is Wire, Other', 'names to choose from')

        listed = 'import sys\nfrom wirematrix import Circuit, choose\ndef wire(name):\n    circuit = Circuit(name)\n'
        listed += "    circuit.add_input('A') >> circuit.add_output('Y')\n    return circuit\n"
        listed += "circuits = [wire('One'), wire('Two')]\n"
        listed += "if __name__ == '__main__':\n    circuits = choose(circuits, sys.argv[1:])\n"
        chooser = directory.child('listed.py').spew(listed, 'UTF-8')
        code, output = run('run', chooser)
        like_ok(output, r'(?s)ok    One: .*ok    Two: ', 'circuits of a list')
        code, output = run('run', '--open', chooser, 'Two')
        is_ok(code, 0, 'exit code with a name for the script')
        ok('One' not in output and 'note' not in output, 'the script leaves only this circuit')
        ok(directory.child('build', 'Two.rle').exists, 'which is opened')
        ok(not directory.child('build', 'One.rle').exists, 'and no other')
        code, output = run('run', chooser, 'Three')
        is_ok(code, 1, 'exit code with a wrong name for the script')
        like_ok(output, r'FAIL .*no circuit Three, there is One, Two', 'its error')
        code, output = run('check', '--engine', 'wireworld', chooser)
        like_ok(output, r'(?s)ok    One .*ok    Two ', 'check takes all of them')
    with mock.patch.dict(os.environ, GOLLY=str(directory.child('missing'))):
        is_ok(run('run', '--open', source)[0], 1, 'exit code without Golly')
    is_ok(run('run', '--nope', source)[0], 2, 'unknown option')

with subtest('check'):
    code, output = run('check', 'Xor')
    is_ok(code, 0, 'exit code')
    like_ok(output, r'ok    Xor variant 0 \(wireworld\)', 'result')
    code, output = run('check', GATES, '--engine', 'wireworld')
    is_ok(code, 0, 'exit code of a file with elements')
    for name in ('Nand', 'Nor', 'Or', 'Xor'):
        like_ok(output, rf'ok    {name} variant 0 \(wireworld\)', f'{name} of a file')
    code, output = run('check', CIRCUIT)
    is_ok(code, 0, 'exit code of a circuit')
    like_ok(output, r'ok    XorWires \(wireworld\)', 'result of a circuit')

with subtest('projects with files of the same name'), tempdir() as directory:
    for project in ('First', 'Second'):
        directory.child(project).make_path()
        directory.child(project, 'parts.py').spew(
            f"from wirematrix import Circuit\ncircuit = Circuit('{project}')\ncircuit.add_input('A') >> circuit.add_output('Y')\n",
            'UTF-8',
        )
        directory.child(project, 'main.py').spew('from parts import circuit\n', 'UTF-8')
    scripts = [directory.child(project, 'main.py') for project in ('First', 'Second', 'First')]
    found = [circuit.name for script in scripts for circuit in load_circuits(script)]
    is_deeply_ok(found, ['First', 'Second', 'First'], 'each script gets the one beside it')

with subtest('export and import'), tempdir() as directory:
    code, _ = run('export', 'Xor', '-o', directory, '--orientations')
    is_ok(code, 0, 'exit code of export')
    is_ok(len(directory.list()), 32, 'all orientations of all variants')

    target = directory.child('gate.py')
    command = ['import', directory.child('Xor-0-r0.rle'), '-o', target]
    command += ['--in', 'A=1,0', '--in', 'B=1,4', '--out', 'Y=5,2']
    code, output = run(*command)
    is_ok(code, 0, 'exit code of import')
    like_ok(output, r'A=1 B=0  ->  Y=1', 'truth table')
    found = load_subjects(str(target))[0]
    assert isinstance(found, type)
    is_ok(found.__name__, 'Xor0R0', 'a name made of the one of the file')
    imported = Entity(found).element.variants[0]
    ok((imported.cells, imported.ports) == (xor.cells, xor.ports), 'same shape')
    is_ok((imported.delay, imported.period), (xor.delay, xor.period), 'same timing')
    code, output = run('check', target)
    is_ok(code, 0, 'its logic() is the measured one')
    like_ok(output, r'ok    Xor0R0 variant 0', 'the class of the file is checked')
    like_ok(run(*command[:2], '--delay', '4', *command[-6:])[1], r'raise NotImplementedError', 'logic not measured')
    is_ok(run(*command)[0], 1, 'a definition is never overwritten')
    like_ok(run(*command[:-8], '--period', '6-9', *command[-6:])[1], r"period='6-9'", 'range of periods')
    is_ok(run(*command, '--period', 'fast')[0], 2, 'not a period')

with subtest('export of a circuit'), tempdir() as directory:
    for format in ('rle', 'png', 'gif', 'text'):
        is_ok(run('export', CIRCUIT, '-o', directory, '--format', format)[0], 0, format)
    is_ok(run('export', CIRCUIT, '-o', directory, '-g', '76')[0], 0, '76 generations')
    grid = read_pattern(directory.child('XorWires.rle'))
    # Wires of 4 cells are added on each side of the circuit. The other heads are in the lamps.
    right = max(x for x, _ in grid)
    ok(HEAD in [s for (x, _), s in grid.items() if x == right - 4], 'the head is on Y')
    is_deeply_ok(directory.child('XorWires.png').slurp()[:8], b'\x89PNG\r\n\x1a\n', 'picture')
    diagram = load_circuits(CIRCUIT)[0].element.variants[0].diagram()
    is_ok(directory.child('XorWires.txt').slurp('UTF-8'), diagram + '\n', 'the diagram alone')
    code, output = run('export', CIRCUIT, '-o', directory, '--format', 'text', '-g', '1')
    is_ok(code, 1, 'no diagram after generations')
    code, output = run('export', CIRCUIT, 'Xor', '-o', directory, '--format', 'mermaid')
    is_ok(code, 0, 'mermaid')
    like_ok(directory.child('XorWires.mmd').slurp('UTF-8'), r'flowchart LR\n', 'flowchart of a circuit')
    ok(directory.child('Xor.mmd').stat(), 'and one of an element, whatever shapes it has')
    for args in (['-g', '1'], ['--orientations'], ['--scale', '2']):
        is_ok(run('export', CIRCUIT, '-o', directory, '--format', 'mermaid', *args)[0], 1, f'no {args[0]} there')
    is_ok(
        run('export', CIRCUIT, 'Xor', 'Lamp', '-o', directory, '--format', 'verilog-wireworld')[0],
        0,
        'verilog-wireworld',
    )
    like_ok(
        directory.child('XorWires.wireworld.v').slurp('UTF-8'), r'output wire light_Alarm,\n', 'a pin for each alarm'
    )
    like_ok(directory.child('Xor-1.wireworld.v').slurp('UTF-8'), r'(?m)^module Xor_1 \($', 'a module for each shape')
    for args in (['-g', '1'], ['--orientations'], ['--scale', '2'], ['--leads', '2'], ['--until', '9']):
        is_ok(
            run('export', CIRCUIT, '-o', directory, '--format', 'verilog-wireworld', *args)[0],
            1,
            f'no {args[0]} in a chip',
        )
    is_ok(run('export', CIRCUIT, 'Xor', '-o', directory, '--format', 'verilog-model')[0], 0, 'verilog-model')
    like_ok(directory.child('XorWires.model.v').slurp('UTF-8'), r'assign Y = A \^ B;', 'the logic of an element')
    ok(directory.child('Xor.model.v').stat(), 'and one file for an element, whatever shapes it has')
    for args in (['-g', '1'], ['--orientations'], ['--scale', '2'], ['--leads', '2']):
        is_ok(
            run('export', CIRCUIT, '-o', directory, '--format', 'verilog-model', *args)[0],
            1,
            f'no {args[0]} in a model',
        )
    throws_ok(
        lambda: render_entity(load_circuits(CIRCUIT)[0], str(directory.child('xor.v'))),
        re.compile('ends with .wireworld.v or with .model.v'),
        'a file of Verilog tells what is in it',
    )

with subtest('usage'):
    code, output = run('--help')
    is_ok(code, 0, 'exit code of --help')
    like_ok(output, r'^Usage: wirematrix COMMAND', 'usage')
    for args in ([], ['nope'], ['check'], ['check', 'Xor', '--nope'], ['import', 'a', 'b']):
        code, output = run(*args)
        is_ok(code, 2, f'exit code of {args}')
        like_ok(output, r'Usage: wirematrix', f'usage of {args}')
    like_ok(run('check', 'Xor', '--engine', 'x')[1], r'invalid for option engine', 'choices')
    is_ok(run('check', 'nope.py')[0], 1, 'exit code of a missing file')
    like_ok(run('check', 'Nope')[1], r'Nope is not an element of the library', 'unknown element')

done_testing()
