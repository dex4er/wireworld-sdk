import random
import re
import shutil
import subprocess
from collections.abc import Iterable
from dataclasses import replace
from typing import Any

from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wirematrix import CONDUCTOR, HEAD, TAIL, Circuit, Entity, Grid
from wirematrix.element import Variant
from wirematrix.golly import find_bgolly
from wirematrix.library import (
    Alarm,
    And,
    Bar,
    CharacterDisplay,
    Counter,
    FlipFlopT,
    Lamp,
    Multiplexer,
    Nand,
    Or,
    Pixel,
    PixelDisplay,
    SerialAdder,
    SevenSegment,
    TickerDisplay,
    Xor,
)
from wirematrix.library.composite.seven_segment import LIT
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES
from wirematrix.verilog import identifier, needed, to_verilog

EXAMPLES = curfile().dirname().sibling('example')
run = ENGINES['bgolly' if find_bgolly() else 'wireworld']
chance = random.Random(1)

# A program for the simulator: it gives the inputs of each tick, and writes what is on the outputs in the same tick.
BENCH = """
module bench;
    reg clk = 0, reset = 1;
    reg [{wide}:0] given [0:{last}];
    reg [{wide}:0] in = 0;
    wire [{out}:0] found;
    integer tick;
    {name} chip (.clk(clk), .reset(reset){ports});
    initial begin
        $readmemb("given.txt", given);
        #1 clk = 1; #1 clk = 0; reset = 0;
        for (tick = 0; tick <= {last}; tick = tick + 1) begin
            in = given[tick];
            #1 $display("%b", found);
            clk = 1; #1 clk = 0;
        end
        $finish;
    end
endmodule
"""


def chip(name: str, shape: Variant, signals: dict[str, set[int]], ticks: int) -> dict[str, list[bool]]:
    """What the outputs and the lights of the Verilog are in each tick, with signals on the inputs in some of them."""
    text = to_verilog(name, shape)
    names = [*re.findall(r'^ +output wire (\w+)', text.partition(');')[0], re.MULTILINE)]
    inputs = [*shape.inputs]
    ports = ''.join(f', .{port}(in[{index}])' for index, port in enumerate(inputs))
    ports += ''.join(f', .{port}(found[{index}])' for index, port in enumerate(names))
    bench = BENCH.format(name=name, wide=max(len(inputs) - 1, 0), out=len(names) - 1, last=ticks - 1, ports=ports)
    with tempdir() as directory:
        directory.child('chip.v').spew(text + bench, 'UTF-8')
        directory.child('given.txt').spew(
            ''.join(
                ''.join('1' if tick in signals.get(port, ()) else '0' for port in reversed(inputs)) + '\n'
                if inputs
                else '0\n'
                for tick in range(ticks)
            ),
            'UTF-8',
        )
        subprocess.run(['iverilog', '-Wall', '-g2005', '-o', 'chip', 'chip.v'], cwd=str(directory), check=True)
        done = subprocess.run(['vvp', '-n', 'chip'], cwd=str(directory), check=True, capture_output=True, text=True)
    rows = [line for line in done.stdout.split() if re.fullmatch('[01xz]+', line)]
    return {port: [row[-1 - index] == '1' for row in rows] for index, port in enumerate(names)}


def sent(shape: Variant, signals: dict[str, set[int]], dark: Iterable[tuple[int, int]] = ()) -> Grid:
    """The cells without some of them, and the signals waiting on wires before the inputs."""
    grid = Grid({point: state for point, state in shape.cells.items() if point not in {*dark}})
    for name, port in shape.inputs.items():
        times = signals.get(name, set[int]())
        for step in range(max(times, default=0) + 2):
            point = (port.at[0] + step * port.facing[0], port.at[1] + step * port.facing[1])
            grid[point] = HEAD if step in times else TAIL if step - 1 in times else CONDUCTOR
    return grid


with subtest('Names'):
    is_ok(identifier('SevenSegment-2.A'), 'SevenSegment_2_A', 'only letters and digits')
    is_ok(identifier('4 bits'), '_4_bits', 'not a digit at the start')
    is_ok(identifier('wire'), 'wire_', 'no word of the language')
    is_ok(identifier('ż'), '_', 'and only ASCII')

with subtest('What only shines'):
    shapes: dict[str, Any] = {
        'Lamp': Lamp(),
        'Lamp(2)': Lamp(2),
        'Lamp(3)': Lamp(3),
        'Alarm': Alarm(),
        'Alarm(3)': Alarm(3),
        'Bar': Bar(40, 8),
        'Pixel': Pixel(8),
        'SevenSegment': SevenSegment(),
        'PixelDisplay': PixelDisplay(),
        'CharacterDisplay': CharacterDisplay('AB12'),
        'TickerDisplay': TickerDisplay('AB12'),
    }
    for name, what in shapes.items():
        for number, shape in enumerate(Entity(what).element.variants):
            least = shape.period.least if shape.period else 3
            signals = {port: {least * slot for slot in range(200) if chance.random() < 0.7} for port in shape.inputs}
            dark = {point for light in shape.lights.values() for point in light.cells}
            ok(dark and dark < shape.cells.keys(), f'{name} variant {number} has lights')
            same = all(
                {p: s for p, s in run(sent(shape, signals), time).items() if p not in dark}
                == dict(run(sent(shape, signals, dark), time).items())
                for time in (0, 100, 601, 1100)
            )
            ok(same, 'and all the rest is the same without them')
    is_deeply_ok(sorted(Entity(SevenSegment).element.variants[0].lights), [*'ABCDEFG'], 'the bars by their letters')
    is_deeply_ok(
        {*Entity(PixelDisplay).element.variants[0].lights}, {f'D{number}' for number in range(15)}, 'pixels by numbers'
    )

with subtest('The module'):
    text = to_verilog('Or', Entity(Or).element.variants[0])
    like_ok(text, r'(?m)^module Or \($', 'its name')
    like_ok(text, r'input  wire A,\n    input  wire B,\n    output wire Y\n\);', 'the ports')
    is_ok(len(re.findall(r'^    Or_cell ', text, re.MULTILINE)), len(Entity(Or).element.variants[0].cells), 'the cells')
    unlike_ok(text, 'module Or_(lamp|alarm)', 'no lights')
    labelled = Circuit('Labelled', period=6)
    lamp, second = labelled.add(Lamp), labelled.add(Lamp)
    labelled.add_input('A') >> lamp.A
    lamp.Y >> second.A
    second.Y >> labelled.add_output('Y')
    labelled.add_label('8', lamp)
    shape = labelled.element.variants[0]
    is_deeply_ok([*shape.lights], ['8', 'Lamp-2'], 'a light has its label as its name')
    is_deeply_ok([*labelled.simulate().shows], ['8', 'Lamp-2'], 'as in the simulation')
    is_deeply_ok([light.apart for light in shape.lights.values()], [6, 6], 'and it knows how often signals come')
    turned = shape.oriented('r90')
    ok(
        all(light.at in turned.cells and light.cells < turned.cells.keys() for light in turned.lights.values()),
        'turned',
    )
    wires = {point for point in shape.cells if point not in needed(shape)}
    ok(wires > {point for light in shape.lights.values() for point in light.cells}, 'labels are left out')
    outer = Circuit('Outer')
    part = outer.add(labelled)
    outer.add_input('A') >> part.A
    part.Y >> outer.add_output('Y')
    is_deeply_ok([*outer.element.variants[0].lights], ['Labelled.8', 'Labelled.Lamp-2'], 'in a nested circuit')
    like_ok(to_verilog('Outer', outer.element.variants[0]), 'output wire light_Labelled_8,', 'a name for Verilog')
    silent = Entity(Bar(40, 8)).element.variants[0]
    throws_ok(
        lambda: to_verilog('Dark', replace(silent, lights={})),
        re.compile('neither an output nor a light'),
        'nothing to see',
    )

with subtest('In a simulator of Verilog'):
    if not shutil.which('iverilog') or not shutil.which('vvp'):
        skip('no iverilog', 1)
    else:
        for what in (Xor, And, Nand, FlipFlopT, Multiplexer, SerialAdder, Counter(3)):
            element = Entity(what).element
            for number, shape in enumerate(element.variants):
                assert shape.period
                entity, period = Entity(what), shape.period.least
                slots = [{name: slot > 30 and chance.random() < 0.5 for name in shape.inputs} for slot in range(130)]
                signals = {name: {slot * period for slot, on in enumerate(slots) if on[name]} for name in shape.inputs}
                found = chip(element.name, shape, signals, 130 * period + max(shape.delay.values()))
                wrong = 0
                for slot, given in enumerate(slots):
                    entity.input.update(given)
                    entity.logic()
                    wrong += slot > 20 and any(
                        found[name][slot * period + delay] != entity.output[name] for name, delay in shape.delay.items()
                    )
                is_ok(wrong, 0, f'{element.name} variant {number}')

        for rings in (1, 3):
            shape = Entity(Lamp(rings)).element.variants[0]
            found = chip('Lamp', shape, {'A': {20, 23, 26, 60}}, 100)
            way = shape.delay['Y'] // 2
            lit = [tick - way for tick, on in enumerate(found['light']) if on]
            is_deeply_ok(lit, [*range(21, 30), 61, 62, 63], f'Lamp({rings}) is lit as long as signals come')
            found = chip('Alarm', Entity(Alarm(rings)).element.variants[0], {'A': {20}}, 100)
            first = found['light'].index(True)
            ok(all(found['light'][first:]) and first > 20, f'Alarm({rings}) stays lit')

        xor = load_circuits(EXAMPLES.child('basic', 'xor', 'circuit.py'))[0]
        for given in ((), ('A',), ('B',), ('A', 'B')):
            found = chip('XorWires', xor.element.variants[0], {name: {0} for name in given}, 200)
            is_ok(
                sum(on[-1] for name, on in found.items() if name.startswith('light')),
                len(given) + (len(given) == 1),
                f'the alarms of example/basic/xor with {" and ".join(given) or "nothing"}',
            )

        icmp = load_module(EXAMPLES.child('network', 'ping', 'circuit.py')).icmp
        echo = load_module(EXAMPLES.child('network', 'ping', 'echo.py'))
        shape = echo.echo().element.variants[0]
        pings = [(0x1234, 1, b''), (0xFEFE, 1, b''), (7, 8, b'abcd')]
        bits: list[int] = []
        starts: set[int] = set()
        for ping in pings:
            starts.add(len(bits) * echo.STEP)
            bits += [byte >> place & 1 for byte in icmp(8, *ping) for place in range(8)]
        late = shape.delay['Y'] + echo.WORD * echo.STEP
        signals = {'A': {place * echo.STEP for place, on in enumerate(bits) if on}, 'Start': starts}
        found = chip('Echo', shape, signals, len(bits) * echo.STEP + late)['Y']
        replies = sum(1 << place for place in range(len(bits)) if found[place * echo.STEP + late])
        is_ok(
            replies.to_bytes(len(bits) // 8, 'little'),
            b''.join(icmp(0, *ping) for ping in pings),
            'example/network/ping replies',
        )

        clock = load_circuits(EXAMPLES.child('device', 'seven-segment', 'circuit.py'))[0]
        found = chip('Digits', clock.element.variants[0], {}, 4 * 768)
        digits = {
            frozenset(letter for letter in LIT if f'{digit:X}' in LIT[letter]): f'{digit:X}' for digit in range(16)
        }
        seen = [
            digits.get(frozenset(name[-1] for name, on in found.items() if on[tick]), '?')
            for tick in range(700, 3072, 768)
        ]
        is_ok(''.join(seen), '0123', 'example/device/seven-segment counts')

done_testing()
