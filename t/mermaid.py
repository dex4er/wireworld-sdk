import re

from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wireworld import Circuit, Entity, Wire, render_entity
from wireworld.library import And, Cross, CrossAnd, Delay, FlipFlopD, Memory, Nand, Nor, Not, Or, Xor
from wireworld.mermaid import to_mermaid, waves
from wireworld.project import load_circuits

EXAMPLES = curfile().dirname().sibling('example')


def body(entity: Entity | Circuit) -> list[str]:
    """The lines after the head of the diagram, without their indentation."""
    return [line.strip() for line in to_mermaid(entity).splitlines()[4:]]


def arrows(circuit: Circuit) -> list[str]:
    """The arrows without their numbers."""
    return sorted(re.sub(r'e\d+@', '', line) for line in body(circuit) if '-->' in line)


with subtest('Circuit'):
    circuit = Circuit('Inverted')
    a, b = circuit.add_input('A'), circuit.add_input('B')
    xor, last = circuit.add(Xor), circuit.add(Not)
    a >> xor.A
    b >> xor.B
    xor.Y >> last.A
    last.Y >> circuit.add_output('Y')
    is_ok(
        to_mermaid(circuit),
        """\
---
title: "Inverted"
---
flowchart LR
    A(["A"])
    B(["B"])
    Xor("Xor [=1]")
    Not("Not [1#92;]")
    Y(["Y"])
    Not e1@--> Y
    A e2@-->|"A"| Xor
    B e3@-->|"B"| Xor
    Xor e4@--> Not
    e1@{ step: 3 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    e4@{ step: 2 }
""",
        'the whole diagram',
    )

with subtest('Element'):
    is_deeply_ok(
        body(Entity(Xor)),
        [
            'element("Xor [=1]")',
            'in0(["A"])',
            'in1(["B"])',
            'out0(["Y"])',
            'in0 e1@--> element',
            'in1 e2@--> element',
            'element e3@--> out0',
            'e1@{ step: 1 }',
            'e2@{ step: 1 }',
            'e3@{ step: 2 }',
        ],
        'it is alone with its ports',
    )

with subtest('Symbols'):
    for gate, symbol in (
        (And, '#amp;'),
        (Nand, '#amp;#92;'),
        (Nor, '≥1#92;'),
        (Not, '1#92;'),
        (Or, '≥1'),
        (Xor, '=1'),
    ):
        is_ok(body(Entity(gate))[0], f'element("{gate.__name__} [{symbol}]")', gate.__name__)
    is_ok(body(Entity(FlipFlopD))[0], 'element("FlipFlopD")', 'not each element has one')

with subtest('Ports'):
    circuit = Circuit('Loop')
    memory = circuit.add(Memory(1, 8, 6, tap=20))
    first, second = circuit.add(FlipFlopD), circuit.add(FlipFlopD)
    memory.Q >> first.D
    memory.Tap >> first.C
    memory.Tap >> second.C
    first.Q >> second.D
    is_deeply_ok(
        arrows(circuit),
        [
            'FlipFlopD -->|"D"| FlipFlopD_2',
            'Memory -->|"Q → D"| FlipFlopD',
            'Memory -->|"Tap → C"| FlipFlopD',
            'Memory -->|"Tap → C"| FlipFlopD_2',
        ],
        'their names are there when there is more than one',
    )

with subtest('Steps'):
    for title, given, wanted in (
        ('a gate waits for all of its signals', 'AX AB BX XY', {'A': 0, 'B': 1, 'X': 2, 'Y': 3}),
        ('a loop is not waited for', 'CF FN NF FY', {'C': 0, 'F': 1, 'N': 2, 'Y': 2}),
        ('a loop alone starts at its first node', 'FN NF', {'F': 0, 'N': 1}),
        ('a node that leads to itself', 'FF FY', {'F': 0, 'Y': 1}),
        ('nothing', '', {}),
    ):
        is_deeply_ok(waves([(arrow[0], arrow[1]) for arrow in given.split()]), wanted, title)

with subtest('Wires and crossings'):
    circuit = Circuit('Crossed')
    a, b = circuit.add_input('A'), circuit.add_input('B')
    wire = circuit.add(Wire([(x, 0) for x in range(8)]))
    cross, again, late = circuit.add(Cross), circuit.add(Cross), circuit.add(Delay(20))
    a >> wire.A
    wire.Y >> cross.A
    b >> cross.B
    cross.Y >> again.A
    cross.Z >> again.B
    again.Y >> late.A
    late.Y >> circuit.add_output('Y')
    again.Z >> circuit.add_output('Z')
    is_deeply_ok(arrows(circuit), ['A --> Delay', 'B --> Z', 'Delay --> Y'], 'only the delay is an element')

    circuit = Circuit('Row')
    order = circuit.add_input('C')
    gates = [circuit.add(CrossAnd) for _ in range(2)]
    for number, gate in enumerate(gates):
        order >> gate.A
        circuit.add_input(f'D{number}') >> gate.B
        gate.Y >> circuit.add_output(f'Q{number}')
        order = gate.Z
    is_deeply_ok(
        [arrow for arrow in arrows(circuit) if 'C ' in arrow[:2]],
        ['C -->|"A"| CrossAnd', 'C -->|"A"| CrossAnd_2'],
        'a signal that goes across a gate comes from its source',
    )

with subtest('Nested circuits'):

    def equal(name: str) -> Circuit:
        circuit = Circuit(name)
        xor, last = circuit.add(Xor), circuit.add(Not)
        circuit.add_input('A') >> xor.A
        circuit.add_input('B') >> xor.B
        xor.Y >> last.A
        last.Y >> circuit.add_output('Y')
        return circuit

    circuit = Circuit('Parity')
    first, second = circuit.add(equal('First')), circuit.add(equal('Second'))
    circuit.add_input('A') >> first.A
    circuit.add_input('B') >> first.B
    first.Y >> second.A
    circuit.add_input('C') >> second.B
    second.Y >> circuit.add_output('Y')
    circuit.add_label('SAME', first)
    lines = body(circuit)
    frame = lines.index('subgraph Second["Second"]')
    is_deeply_ok(
        lines[frame : frame + 4],
        ['subgraph Second["Second"]', 'Xor_2("Xor [=1]")', 'Not_2("Not [1#92;]")', 'end'],
        'frame',
    )
    is_deeply_ok(
        arrows(circuit),
        [
            'A -->|"A"| Xor',
            'B -->|"B"| Xor',
            'C -->|"B"| Xor_2',
            'Not -->|"A"| Xor_2',
            'Not_2 --> Y',
            'Xor --> Not',
            'Xor_2 --> Not_2',
        ],
        'the arrows go through the frames',
    )
    ok('subgraph First["First (SAME)"]' in lines, 'a label of a frame')

with subtest('Labels'):
    circuit = Circuit('Labels')
    a, y = circuit.add_input('end'), circuit.add_output('Y')
    gate, cross = circuit.add(Not), circuit.add(Cross)
    a >> gate.A
    gate.Y >> cross.A
    a >> cross.B
    cross.Y >> y
    for text, at in (
        ('end', a),
        ('NOT', gate),
        ('OUT', y),
        ('8-BIT\nCOUNTER', gate),
        ('A "B" #1 <\\ &', gate.A),
        ('X', cross),
        ('TITLE', (0, -20)),
    ):
        circuit.add_label(text, at)
    is_deeply_ok(
        [line for line in body(circuit) if '@' not in line],
        [
            'end_(["end"])',
            'Not("Not [1#92;] (8-BIT COUNTER) (A #quot;B#quot; #35;1 #lt;#92; #amp;)")',
            'Y(["Y (OUT)"])',
        ],
        'next to the names, without the ones that repeat a name or belong to no node',
    )
    is_ok(to_mermaid(Circuit('A "B"')).splitlines()[1], r'title: "A \"B\""', 'the title is a string of YAML')

with subtest('Examples'), tempdir() as directory:
    for script, name in (('serial-adder/circuit.py', 'SerialAdder'), ('dice/circuit.py', 'Dice')):
        circuit = next(c for c in load_circuits(EXAMPLES.child(*script.split('/'))) if c.name == name)
        written = to_mermaid(circuit)
        is_ok(render_entity(circuit, directory.child(f'{name}.mmd')).slurp('UTF-8'), written, f'{name} in a file')
        ids = {line.split('(')[0].strip() for line in written.splitlines() if line.endswith('")')}
        ends = {end for line in body(circuit) if '-->' in line for end in (line.split()[0], line.split()[-1])}
        is_deeply_ok(sorted(ends - ids - set(circuit.pins)), [], 'each arrow joins elements that are there')

done_testing()
