"""What is made of the examples and kept with them, compared with what the scripts make now: the flowcharts in the READMEs, and each circuit
for Golly and as a chip, and some as a drawing. With UPDATE=1 all of them are written anew.
"""

import os
import re
from os.path import exists

from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wirematrix.golly import HOME
from wirematrix.mermaid import to_mermaid
from wirematrix.project import load_circuits, load_module
from wirematrix.render import render_entity

ROOT = curfile().dirname().dirname()
# The files have the usual colours, whatever the person who makes them likes.
os.environ.pop('WIREMATRIX_COLORS', None)
BLOCK = re.compile(r'```mermaid\n(.*?)```\n', re.DOTALL)
# The circuits in the README of each example, by their scripts, in the order in which they are there.
EXAMPLES = {
    'cpu/accumulator': {'circuit.py': ['Accumulator']},
    'device/adding-machine': {'circuit.py': ['AddingMachine']},
    'device/addition': {'circuit.py': ['Addition']},
    'cpu/add': {'circuit.py': ['Add']},
    'cpu/arithmetic': {'circuit.py': ['Arithmetic']},
    'cpu/bitwise': {'circuit.py': ['Bitwise']},
    'cpu/comparator': {
        'circuit.py': ['Comparator'],
        'one_bit.py': ['OneBit'],
        'four_bits.py': ['FourBits', 'Link'],
    },
    'sequential/counter': {'circuit.py': ['Counter']},
    'sequential/decade-counter': {'circuit.py': ['DecadeCounter'], 'reset.py': ['DecadeWithReset']},
    'device/dice': {'circuit.py': ['Dice']},
    'device/digital-clock': {'circuit.py': ['DigitalClock']},
    'sequential/flip-flop': {'circuit.py': ['FlipFlopFor6']},
    'basic/full-adder': {
        'circuit.py': ['FullAdder'],
        'four_bits.py': ['Adder'],
        'nor.py': ['NorFullAdder'],
        'lookahead.py': ['Lookahead'],
    },
    'basic/half-adder': {'circuit.py': ['HalfAdder']},
    'device/inception': {'row.py': ['Row']},
    'cpu/interrupt': {'circuit.py': ['Interrupt']},
    'device/kitt': {'circuit.py': ['Kitt']},
    'device/message': {'circuit.py': ['Message']},
    'cpu/mov': {'circuit.py': ['Mov']},
    'basic/multiplexer': {'circuit.py': ['Multiplexer'], 'textbook.py': ['Textbook'], 'four_inputs.py': ['Gates']},
    'network/one-wire': {'circuit.py': ['OneWire']},
    'network/ping': {'circuit.py': ['Ping']},
    'cpu/program': {'circuit.py': ['Program']},
    'sequential/pseudo-random': {'circuit.py': ['Random']},
    'cpu/ram': {'circuit.py': ['Ram']},
    'sequential/register': {'circuit.py': ['Register']},
    'sequential/serial-adder': {'circuit.py': ['SerialAdder']},
    'device/seven-segment': {'circuit.py': ['SevenSegment']},
    'device/sign': {'circuit.py': ['Sign']},
    'device/text': {'circuit.py': ['Text']},
    'device/ticker': {'circuit.py': ['Ticker']},
    'network/udp-echo': {'circuit.py': ['UdpEcho']},
    'basic/universal': {'nand.py': ['NandXor']},
    'basic/xor': {'circuit.py': ['XorWires']},
}


def flowcharts(example: str) -> list[str]:
    """The ones that the scripts of an example make."""
    found: list[str] = []
    for script, names in EXAMPLES[example].items():
        circuits = {circuit.name: circuit for circuit in load_circuits(ROOT.child('example', example, script))}
        found += [to_mermaid(circuits[name]) for name in names]
    return found


groups = [file for file in ROOT.child('example').list(dir=True).each() if file.is_dir]
there = [f'{group.basename()}/{file.basename()}' for group in groups for file in group.list(dir=True).each()]
is_deeply_ok(sorted(there), sorted(EXAMPLES), 'each example has a flowchart')
listed = re.findall(r'^\| \[(.+?)\]\((.+?)\)', ROOT.child('example', 'README.md').slurp('UTF-8') or '', re.MULTILINE)
is_deeply_ok(sorted(path for _, path in listed), sorted(EXAMPLES), 'and is in the list of examples')
is_deeply_ok([name for name, _ in listed], [path.split('/')[1] for _, path in listed], 'with its name')

for title, readme, example in (
    ('README.md', ROOT.child('README.md'), 'device/message'),
    *((f'example/{name}/README.md', ROOT.child('example', name, 'README.md'), name) for name in EXAMPLES),
):
    text = readme.slurp('UTF-8') or ''
    wanted = flowcharts(example)
    if os.environ.get('UPDATE') and len(BLOCK.findall(text)) == len(wanted):
        fresh = iter(wanted)
        text = BLOCK.sub(lambda _, fresh=fresh: f'```mermaid\n{next(fresh)}```\n', text)
        readme.spew(text, 'UTF-8')
    is_deeply_ok(BLOCK.findall(text), wanted, title)

for example, scripts in EXAMPLES.items():
    with subtest(f'the files of example/{example}'):
        directory = ROOT.child('example', example)
        circuits = [
            circuit
            for script, names in scripts.items()
            for circuit in load_circuits(directory.child(script))
            if circuit.name in names
        ]
        if example == 'network/ping':
            # The circuit that the chip in echo.v is compared with.
            circuits.append(load_module(directory.child('echo.py')).echo())
        if example == 'device/inception':
            # Their cells are the ones of the row, so there is a single flowchart.
            circuits += [
                circuit
                for script in ('loop.py', 'junction.py', 'inverter.py')
                for circuit in load_circuits(directory.child(script))
            ]
        for circuit in circuits:
            # The comment in .rle tells where it is from, as such a file goes around without the rest of the project.
            source = f'{HOME}/tree/main/example/{example}'
            # The drawing is where a README shows it.
            drawn = f'({circuit.name}.svg)' in (directory.child('README.md').slurp('UTF-8') or '')
            for suffix in ('rle', 'model.v', *(['svg'] if drawn else [])):
                file = directory.child(f'{circuit.name}.{suffix}')
                if os.environ.get('UPDATE'):
                    render_entity(circuit, file, source=source)
                with tempdir() as fresh:
                    wanted = render_entity(circuit, fresh.child(str(file.basename())), source=source).slurp('UTF-8')
                is_ok(file.slurp('UTF-8') if exists(str(file)) else '', wanted, str(file.basename()))

done_testing()
