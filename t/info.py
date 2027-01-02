import contextlib
import io
import random
import re
from dataclasses import asdict, fields
from typing import Any
from unittest import mock

from Pyjo.File import curfile, tempdir
from Pyjo.JSON import from_json
from Pyjo.Test import *
from Pyjo.YAML import load_all

from wirematrix import Circuit, Entity, library
from wirematrix.cli import main
from wirematrix.info import CircuitInfo, answers, measure, technology, write_info
from wirematrix.library import Clock, Delay, FlipFlopT, Lamp, Memory, Nand, Not, Xor
from wirematrix.project import load_circuits

EXAMPLES = curfile().dirname().sibling('example')


def rows(entity: Entity | Circuit, variant: int = 0) -> dict[str, str]:
    """The lines with a name, by this name."""
    found = re.findall(r'^ {2}(\w+) +(.*)$', write_info(measure(entity, variant)), re.MULTILINE)
    return dict(found)


def example(name: str, script: str = 'circuit.py') -> Circuit:
    return load_circuits(EXAMPLES.child(name, script))[0]


with subtest('An element'):
    is_deeply_ok(
        rows(Entity(Nand)),
        {
            'size': '6x13, 27 cells, 35% full',
            'neighbours': '1 cell with 1, 5 with 2, 7 with 3, 8 with 4, 4 with 5, 2 with 6, 78% with 3 or more',
            'electrons': '3 at the start',
            'inputs': 'A, B',
            'outputs': 'Y after 5',
            'technology': '4 generations from one signal to the next one, with a clock or a memory inside',
        },
        'its first shape',
    )
    like_ok(rows(Entity(Nand), 1)['technology'], r'^6 generations', 'the second one')
    like_ok(rows(Entity(Xor))['technology'], r'^5 or more generations', 'without a clock')
    like_ok(rows(Entity(Delay(20)))['size'], r', 21 cells,', 'only a wire')

with subtest('A circuit'):
    counter = Circuit('Counter')
    clock = counter.add(Clock(264, pace=6))
    flip_flop = counter.add(FlipFlopT)
    clock.Y >> flip_flop.T
    flip_flop.Q >> counter.add_output('Q')
    counter.add_label('CLOCK', clock)
    found = rows(counter)
    is_ok(found['technology'], '6 generations from one signal to the next one', 'the pace of the clock')
    is_ok(found['clock'], 'a tick each 264 generations, the time of 44 signals', 'and its ticks')
    like_ok(found['elements'], r'^2, ', 'elements')
    like_ok(found['wires'], r'^2, ', 'wires')
    like_ok(found['labels'], r'^1, ', 'labels')
    # The flip-flop shows its new state a period later.
    late = counter.element.variants[0].delay['Q'] + 6
    is_ok(found['answer'], f'Q {late} generations after a tick at the latest, in the first 8 ticks', 'the new state')
    ok('feedback' not in found and 'circuits' not in found and 'memory' not in found, 'nothing of what is not there')

    outer = Circuit('Outer')
    first, second = outer.add(Memory(5, 8, 6)), outer.add(Memory(1, 8, 6))
    inner = Circuit('Inner', period=6)
    gate = inner.add(Nand)
    for name in ('A', 'B'):
        inner.add_input(name) >> gate.ports[name]
    gate.Y >> inner.add_output('Y')
    part = outer.add(inner)
    first.Q >> part.A
    second.Q >> part.B
    part.Y >> outer.add_output('Y')
    found = rows(outer)
    is_ok(found['memory'], 'a round of 48 generations, in 2 loops', 'loops of memory')
    is_ok(found['circuits'], '1 nested: Inner', 'a nested circuit')
    like_ok(found['elements'], r'^3, ', 'with its elements')
    like_ok(found['wires'], r'^6, ', 'and its wires')

with subtest('Neighbours'):

    def neighbours(entity: Entity | Circuit, variant: int = 0) -> dict[int, int]:
        return {one.neighbours: one.cells for one in measure(entity, variant).neighbours}

    is_deeply_ok(neighbours(Entity(Delay(20))), {1: 2, 2: 19}, 'a wire has two, but for its ends')
    clock = neighbours(Entity(Clock(20)))
    is_ok(clock[1], 1, 'a clock has only the end of its way out')
    ok(max(clock) > 2, 'and more of them where this way leaves the loop')
    is_deeply_ok(neighbours(Entity(Not), 2), {1: 2, 2: 11, 3: 2, 4: 2}, 'a gate')

    def wire(label: str = '', lamp: bool = False) -> Circuit:
        circuit = Circuit('Wire')
        delay = circuit.add(Delay(20), at=(10, 10))
        circuit.add_input('A', at=(0, 12)) >> delay.A
        if lamp:
            light = circuit.add(Lamp, at=(40, 11))
            delay.Y >> light.A
            light.Y >> circuit.add_output('Y', at=(60, 12))
        else:
            delay.Y >> circuit.add_output('Y', at=(60, 12))
        if label:
            circuit.add_label(label, at=(20, 30))
        return circuit

    plain = neighbours(wire())
    is_ok({*plain}, {1, 2}, 'a wire with a delay')
    is_deeply_ok(neighbours(wire('ABC')), plain, 'a label does not count')
    is_deeply_ok(neighbours(wire(lamp=True)), plain, 'nor does what only shines')

with subtest('Capacity'):
    # The bits that change and the constant ones. Each element of the library has to be here.
    kept: dict[str, tuple[Any, int, int]] = {
        'Alarm': (library.Alarm(), 1, 0),
        'BitSequence': (library.BitSequence(5, 8, 6), 0, 8),
        'CharacterDisplay': (library.CharacterDisplay('ABC'), 0, 45),
        'Counter': (library.Counter(4), 5, 0),
        'Deserializer': (library.Deserializer(4), 8, 0),
        'FlipFlopD': (library.FlipFlopD(), 1, 0),
        'FlipFlopJK': (library.FlipFlopJK(), 1, 0),
        'FlipFlopRS': (library.FlipFlopRS(), 1, 0),
        'FlipFlopT': (library.FlipFlopT(), 1, 0),
        'Memory': (library.Memory(5, 8, 6, write=True), 8, 0),
        'Register': (library.Register(4), 4, 0),
        'Rom': (library.Rom([3, 5, 2], 4), 0, 12),
        'SerialAdder': (library.SerialAdder(), 1, 0),
        'SerialComparator': (library.SerialComparator(), 2, 0),
        'SerialSubtractor': (library.SerialSubtractor(), 1, 0),
        'Serializer': (library.Serializer(4), 3, 0),
        'SevenSegment': (library.SevenSegment(), 0, 112),
        'SevenSegmentDecoder': (library.SevenSegmentDecoder(), 0, 112),
        'Shift': (library.Shift(3, 6), 3, 0),
        'TickerDisplay': (library.TickerDisplay('ABC'), 2, 45),
    }
    nothing: dict[str, Any] = {
        'Adder': library.Adder(4),
        'Bar': library.Bar(40, 8),
        'Clock': library.Clock(96, pace=6),
        'Delay': library.Delay(20),
        'Pixel': library.Pixel(8),
    }
    for name in {*library.__all__} - kept.keys() - nothing.keys():
        nothing[name] = getattr(library, name)()
    for name, (instance, changing, constant) in kept.items():
        found = measure(Entity(instance)).capacity
        is_deeply_ok([found.bits, found.constant], [changing + constant, constant], name)

    def changes(instance: Any) -> bool:
        """Whether the object has another state after some signals."""
        entity = Entity(instance)
        ports = {*entity.input, *entity.output, 'shows'}
        seen: set[str] = set()
        for _ in range(50):
            entity.input.update({name: random.random() < 0.5 for name in entity.input})
            entity.logic()
            seen.add(
                str(
                    {
                        name: value
                        for name, value in vars(entity.instance).items()
                        if name not in ports and name != 'memory'
                    }
                )
            )
        return len(seen) > 1

    is_deeply_ok(
        [name for name, one in nothing.items() if measure(Entity(one)).capacity.bits], [], 'none in the others'
    )
    is_deeply_ok([name for name, one in nothing.items() if changes(one)], ['Doubler'], 'which have no state to keep')
    is_ok(rows(Entity(library.FlipFlopD))['capacity'], '1 bit', 'what is written for a flip-flop')
    is_ok(rows(Entity(library.SevenSegment))['capacity'], '112 bits, constant', 'for a table')
    is_ok(
        rows(example('network/ping'))['capacity'],
        '138 bits, 72 of them constant',
        'and for a circuit, with the nested ones',
    )
    ok('capacity' not in rows(Entity(Xor)), 'and nothing for a gate')

with subtest('Examples'):
    for name, script, pace in (
        ('device/digital-clock', 'circuit.py', 6),
        ('device/seven-segment', 'circuit.py', 6),
        ('device/seven-segment', 'period4.py', 4),
        ('sequential/counter', 'circuit.py', 6),
    ):
        circuit = example(name, script)
        assert circuit.element
        is_ok(technology(circuit)[0], pace, f'{name}/{script} has signals {pace} apart')
        found = rows(circuit)
        cells = [
            int(number)
            for name in ('elements', 'wires', 'labels')
            for number in re.findall(r'(\d+) cell', found.get(name, ''))
        ]
        ports = sum(cells) - len(circuit.element.variants[0].cells)
        is_ok(ports, 0, 'each cell belongs to something')

with subtest('The time until the answer'):
    wires = Circuit('Wires')
    lamp = wires.add(Lamp)
    wires.add_input('A') >> lamp.A
    lamp.Y >> wires.add_output('Y')
    is_ok(
        rows(wires)['answer'],
        f'{wires.element.variants[0].delay["Y"]} generations from the inputs to the last output',
        'with inputs and outputs',
    )
    ok('answer' not in rows(example('device/ticker')), 'nothing without a clock')
    ok('answer' not in rows(example('sequential/serial-adder')), 'nor when it never comes to rest')
    clock = example('device/digital-clock')
    found = answers(clock)
    is_deeply_ok(sorted(found), ['Pixel', 'SevenSegment'], 'what can be seen on a clock')
    # The fourth minute is 21:40, with a carry. The next tick but one is the next minute.
    simulation = clock.simulate()
    tick = 326 * 6 + 5 * 2016
    shown: list[str] = []
    for time in (tick, tick + found['SevenSegment'] - 6, tick + found['SevenSegment'] + 6):
        simulation.run(time - simulation.time)
        shown.append(''.join(digit for digit in simulation.shows.values() if isinstance(digit, str)))
    is_deeply_ok([shown[0], shown[2]], ['2139', '2140'], 'it is the time of the change')
    ok(shown[1] != '2140', 'and not before')

with subtest('The command'), tempdir() as directory:

    def info(*args: str) -> tuple[int, str]:
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = main(['info', *args])
        return code, output.getvalue()

    code, output = info('Xor')
    is_ok(code, 0, 'exit code')
    like_ok(
        output,
        r'(?s)^Xor variant 0\n  size .*\nXor variant 1\n  size ',
        'the numbers of each shape',
    )
    with mock.patch('wirematrix.cli.check_entity') as checked:
        info('Xor')
    ok(not checked.called, 'nothing is checked')
    found = measure(Entity(Nand), 1)
    is_deeply_ok(from_json(info('--json', 'Nand')[1].splitlines()[1]), asdict(found), 'a line of JSON for each shape')
    is_deeply_ok(load_all(info('--yaml', 'Nand')[1])[1], asdict(found), 'a document of YAML for each shape')
    script = str(EXAMPLES.child('device', 'digital-clock', 'circuit.py'))
    clock = from_json(info('--json', script)[1])
    is_deeply_ok(load_all(info('--yaml', script)[1]), [clock], 'a circuit as JSON and as YAML')
    is_deeply_ok(clock['clocks'], [{'ticks': 2016, 'signals': 336, 'count': 1}], 'numbers and not text')
    is_ok(clock['elements']['SevenSegment']['count'], 4, 'by the names of elements')
    is_deeply_ok([*clock], [field.name for field in fields(CircuitInfo)], 'with all the fields')
    like_ok(info('--json', '--yaml', 'Xor')[1], 'not both', 'one format at a time')
    text = "from wirematrix import Circuit\nfrom wirematrix.library import Xor\ncircuit = Circuit('Bad')\ncircuit.add(Xor)\n"
    code, output = info(str(directory.child('bad.py').spew(text, 'UTF-8')))
    is_ok(code, 1, 'exit code of a circuit that does not compile')
    is_ok(len(re.findall('not connected', output)), 1, 'whose mistake is told once')
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        main(['info', '--json', str(directory.child('bad.py'))])
    ok(output.getvalue() == '' and 'not connected' in errors.getvalue(), 'mistakes are not among the numbers')

done_testing()
