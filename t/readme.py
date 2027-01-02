"""What is made of the examples and kept with them, compared with what the scripts make now: the flowcharts in the READMEs, and each circuit
for Golly and as a chip. With UPDATE=1 all of them are written anew.
"""

import os
import re
from os.path import exists

from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld.golly import find_bgolly, read_pattern
from wireworld.mermaid import to_mermaid
from wireworld.project import load_circuits, load_module
from wireworld.render import draw, render_entity
from wireworld.verilog_model import to_verilog_model

ROOT = curfile().dirname().dirname()
BLOCK = re.compile(r'```mermaid\n(.*?)```\n', re.DOTALL)
# The circuits in the README of each example, by their scripts, in the order in which they are there.
EXAMPLES = {
    'accumulator': {'circuit.py': ['Accumulator']},
    'adding-machine': {'circuit.py': ['AddingMachine']},
    'addition': {'circuit.py': ['Addition']},
    'arithmetic': {'circuit.py': ['Arithmetic']},
    'bitwise': {'circuit.py': ['Bitwise']},
    'comparator': {
        'circuit.py': ['Comparator'],
        'one_bit.py': ['OneBit'],
        'four_bits.py': ['FourBits', 'Link'],
    },
    'counter': {'circuit.py': ['Counter']},
    'decade-counter': {'circuit.py': ['DecadeCounter'], 'reset.py': ['DecadeWithReset']},
    'dice': {'circuit.py': ['Dice']},
    'digital-clock': {'circuit.py': ['DigitalClock']},
    'flip-flop': {'circuit.py': ['FlipFlopOf6']},
    'full-adder': {
        'circuit.py': ['FullAdder'],
        'four_bits.py': ['Adder'],
        'nor.py': ['NorFullAdder'],
        'lookahead.py': ['Lookahead'],
    },
    'half-adder': {'circuit.py': ['HalfAdder']},
    'inception': {'row.py': ['Row']},
    'interrupt': {'circuit.py': ['Interrupt']},
    'kitt': {'circuit.py': ['Kitt']},
    'message': {'circuit.py': ['Message']},
    'mov': {'circuit.py': ['Mov']},
    'multiplexer': {'circuit.py': ['Multiplexer'], 'textbook.py': ['Textbook'], 'four_inputs.py': ['Gates']},
    'one-wire': {'circuit.py': ['OneWire']},
    'ping': {'circuit.py': ['Ping']},
    'program': {'circuit.py': ['Program']},
    'pseudo-random': {'circuit.py': ['Random']},
    'ram': {'circuit.py': ['Ram']},
    'register': {'circuit.py': ['Register']},
    'serial-adder': {'circuit.py': ['SerialAdder']},
    'seven-segment': {'circuit.py': ['SevenSegment']},
    'sign': {'circuit.py': ['Sign']},
    'text': {'circuit.py': ['Text']},
    'ticker': {'circuit.py': ['Ticker']},
    'udp-echo': {'circuit.py': ['UdpEcho']},
    'universal': {'nand.py': ['NandXor']},
    'xor': {'circuit.py': ['XorWires']},
}


def flowcharts(example: str) -> list[str]:
    """The ones that the scripts of an example make."""
    found: list[str] = []
    for script, names in EXAMPLES[example].items():
        circuits = {circuit.name: circuit for circuit in load_circuits(ROOT.child('example', example, script))}
        found += [to_mermaid(circuits[name]) for name in names]
    return found


there = sorted(str(file.basename()) for file in ROOT.child('example').list(dir=True).each() if file.is_dir)
is_deeply_ok(there, sorted(EXAMPLES), 'each example has a flowchart')

for title, readme, example in (
    ('README.md', ROOT.child('README.md'), 'message'),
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
        if example == 'ping':
            # The circuit that the chip in echo.v is compared with.
            circuits.append(load_module(directory.child('echo.py')).echo())
        if example == 'inception':
            # Their cells are the ones of the row, so there is a single flowchart.
            circuits += [
                circuit
                for script in ('loop.py', 'junction.py', 'inverter.py')
                for circuit in load_circuits(directory.child(script))
            ]
        for circuit in circuits:
            pattern, chip = (directory.child(f'{circuit.name}.{suffix}') for suffix in ('mc', 'model.v'))
            if os.environ.get('UPDATE'):
                render_entity(circuit, chip)
            is_ok(chip.slurp('UTF-8') if exists(str(chip)) else '', to_verilog_model(circuit), str(chip.basename()))
            if not find_bgolly():
                skip('no bgolly', 1)
                continue
            # The same cells may be written in another way by another version of Golly.
            wanted = draw(
                circuit.element.variants[0], [name for name, on in circuit.input.items() if on], 4
            ).normalized()
            if os.environ.get('UPDATE') and not (exists(str(pattern)) and read_pattern(pattern).normalized() == wanted):
                render_entity(circuit, pattern)
            ok(exists(str(pattern)) and read_pattern(pattern).normalized() == wanted, str(pattern.basename()))

done_testing()
