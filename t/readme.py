"""The flowcharts in the READMEs, compared with what the scripts make now. With UPDATE=1 they are written anew."""

import os
import re

from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld.mermaid import to_mermaid
from wireworld.project import load_circuits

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
    'interrupt': {'circuit.py': ['Interrupt']},
    'kitt': {'circuit.py': ['Kitt']},
    'message': {'circuit.py': ['Message']},
    'mov': {'circuit.py': ['Mov']},
    'multiplexer': {'circuit.py': ['Multiplexer'], 'textbook.py': ['Textbook'], 'four_inputs.py': ['Gates']},
    'one-wire': {'circuit.py': ['OneWire']},
    'ping': {'circuit.py': ['Ping']},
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

done_testing()
