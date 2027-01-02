import random
import re
import shutil
import subprocess
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor

from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wirematrix import Circuit, Input, Output
from wirematrix.entity import Model, Shows
from wirematrix.hardware import Hardware
from wirematrix.library import (
    Adder,
    Alarm,
    And,
    Bar,
    BitSequence,
    CharacterDisplay,
    Clock,
    Counter,
    Cross,
    CrossAnd,
    Decoder,
    Delay,
    Demultiplexer,
    Deserializer,
    FlipFlopD,
    FlipFlopJK,
    FlipFlopRS,
    FlipFlopT,
    Imply,
    Lamp,
    Memory,
    Multiplexer,
    Nand,
    Nimply,
    Nor,
    Not,
    NotAllEqual,
    Or,
    Pixel,
    PixelDisplay,
    PriorityEncoder,
    Register,
    Rom,
    SerialAdder,
    SerialComparator,
    Serializer,
    SerialSubtractor,
    SevenSegment,
    SevenSegmentDecoder,
    Shift,
    TickerDisplay,
    Xnor,
    Xor,
)
from wirematrix.library.composite.pixels import glyph
from wirematrix.library.composite.seven_segment import LIT
from wirematrix.project import load_circuits
from wirematrix.stream import alone
from wirematrix.verilog import identifier
from wirematrix.verilog_model import Chip, to_verilog_model

EXAMPLES = curfile().dirname().sibling('example')
TICKS = 400
# At so many of them the lights are looked at too.
LOOKS = 30

# A program for the simulator: it gives the inputs in each tick, and writes what is on the outputs in the same one.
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


def run(circuit: Circuit, text: str, signals: dict[str, set[int]], ticks: int) -> dict[str, str]:
    """What the outputs and the lights are in each tick, as a 0 or a 1 for each of them."""
    header = text.partition(');')[0]
    name = re.findall(r'^module (\w+)', text, re.MULTILINE)[0]
    names = re.findall(r'^ +output wire (\w+)', header, re.MULTILINE)
    inputs = [
        port for port in re.findall(r'^ +input  wire (\w+)', header, re.MULTILINE) if port not in ('clk', 'reset')
    ]
    ports = ''.join(f', .{port}(in[{index}])' for index, port in enumerate(inputs))
    ports += ''.join(f', .{port}(found[{index}])' for index, port in enumerate(names))
    bench = BENCH.format(name=name, wide=max(len(inputs) - 1, 0), out=len(names) - 1, last=ticks - 1, ports=ports)
    pins = [pin for pin, port in circuit.pins.items() if port.source]
    rows = [''.join('1' if tick in signals[pin] else '0' for pin in reversed(pins)) or '0' for tick in range(ticks)]
    with tempdir() as directory:
        directory.child('chip.v').spew(text + bench, 'UTF-8')
        directory.child('given.txt').spew('\n'.join(rows) + '\n', 'UTF-8')
        made = subprocess.run(
            ['iverilog', '-Wall', '-g2005', '-o', 'chip', 'chip.v'], cwd=str(directory), capture_output=True, text=True
        )
        if made.returncode or made.stderr:
            raise ValueError(made.stderr)
        done = subprocess.run(['vvp', '-n', 'chip'], cwd=str(directory), check=True, capture_output=True, text=True)
    found = [line for line in done.stdout.split() if re.fullmatch('[01xz]+', line)]
    return {port: ''.join(row[-1 - index] for row in found) for index, port in enumerate(names)}


def lit(shows: Shows, name: str) -> bool:
    """Whether one of the lights of an element is on, from what it shows as a whole."""
    if isinstance(shows, bool):
        return shows
    if isinstance(shows, str):
        return shows in LIT[name]
    return bool(glyph(shows) >> int(name[1:]) & 1)


def compare(circuit: Circuit, ticks: int = TICKS) -> str:
    """Random signals for the chip and for the simulation, and the first difference, or nothing."""
    chance = random.Random(circuit.name)
    shape = circuit.element.variants[0]
    assert shape.period
    chip = Chip(circuit)
    apart = shape.period.least // chip.beat
    often = chance.choice((0.2, 0.5, 0.8))
    signals = {
        name: {chip.lead + tick for tick in range(0, ticks - chip.lead, apart) if chance.random() < often}
        for name, pin in circuit.pins.items()
        if pin.source
    }
    found = run(circuit, to_verilog_model(circuit), signals, ticks)
    for name in circuit.input:
        circuit.input[name] = False
    simulation = circuit.simulate()
    for name, some in signals.items():
        for tick in sorted(some):
            simulation.send(name, at=(tick - chip.lead) * chip.beat)

    looks = sorted(
        {
            (leaf.start + (tick - chip.lead) * chip.beat, tick, leaf.name, light)
            for tick in chance.sample(range(chip.lead, ticks), LOOKS)
            for leaf in chip.leaves
            for light in leaf.lights
            if leaf.entity.shows is not None
        }
    )
    shown: dict[str, Shows] = {}
    for time, tick, name, light in looks:
        if time > simulation.time or not shown:
            simulation.run(time - simulation.time)
            shown = simulation.shows
        port = identifier('light_' + '.'.join(filter(None, (name, light))))
        if (found[port][tick] == '1') != lit(shown[name], light):
            return f'{port} in the tick {tick}'
    end = max(shape.delay.values(), default=0) + ticks * chip.beat
    simulation.run(max(0, end - simulation.time))
    for name, times in simulation.history.items():
        delay = shape.delay[name]
        wanted = ''.join('1' if delay + (tick - chip.lead) * chip.beat in times else '0' for tick in range(ticks))
        if found[name] != wanted:
            first = next(tick for tick in range(ticks) if found[name][tick] != wanted[tick])
            return f'{name} in the tick {first}'
    return ''


with subtest('The text'):
    half = Circuit('Half', period=6)
    gate = half.add(And)
    half.add_input('A') >> gate.A
    half.add_input('B') >> gate.B
    gate.Y >> half.add_output('Y')
    text = to_verilog_model(half)
    like_ok(text, r'(?m)^module Half \($', 'the module')
    like_ok(text, r'(?m)^    Half_And the_And \(\.A\(A\), \.B\(B\), \.Y\(And_Y\)\);$', 'an element in it')
    like_ok(text, r'(?m)^    assign Y = A & B;$', 'and what it is')
    unlike_ok(text, 'late', 'no registers for wires')
    is_ok(text.count('module Half_And '), 1, 'once')
    text = to_verilog_model(alone(Cross))
    like_ok(text, r'(?m)^    assign Y = A;\n    assign Z = B;$', 'a crossing is only wires')
    is_ok(text.count('\nmodule '), 1, 'without a module')
    is_ok(Hardware(['   a\n     b', '\nc\n']).body, 'a\n  b\nc', 'lines without the indentation around them')

with subtest('An element without lines of its own'):

    class Mine:
        A: Input
        B: Input
        Y: Output

        shapes = Nimply.shapes

        def logic(self) -> None:
            self.Y = self.A and not self.B

    like_ok(
        to_verilog_model(alone(Mine)), r"wire \[3:0\] Y_for = 4'b0010;\n    assign Y = Y_for\[\{B, A\}\];", 'its table'
    )

    class Keeps(Mine):
        def __init__(self) -> None:
            self.kept = False

        def logic(self) -> None:
            self.Y = self.kept
            self.kept = self.A

    throws_ok(
        lambda: to_verilog_model(alone(Keeps)), re.compile('its logic\\(\\) remembers something'), 'not with a state'
    )

with subtest('The elements in a simulator of Verilog'):
    if not shutil.which('iverilog') or not shutil.which('vvp'):
        skip('no iverilog', 1)
    else:
        elements: Sequence[Model | type[Model]] = [
            *(
                Not,
                NotAllEqual,
                Or,
                Xor,
                Xnor,
                Nimply,
                Imply,
                Nand,
                Nor,
                And,
                Multiplexer,
                Demultiplexer,
                Decoder,
                PriorityEncoder,
            ),
            *(Cross, CrossAnd, FlipFlopRS, FlipFlopD, FlipFlopT, FlipFlopJK, FlipFlopRS(on=True), FlipFlopT(on=True)),
            *(
                SerialAdder,
                SerialSubtractor,
                SerialComparator,
                Counter(3),
                Register(3),
                Adder(3),
                Deserializer(4),
                Serializer(4),
            ),
            *(Lamp, Lamp(3), Alarm, Bar(40, 8), Pixel, PixelDisplay, SevenSegment, SevenSegmentDecoder),
            *(CharacterDisplay('AB12?'), TickerDisplay('HELLO'), Rom([5, 3, 6, 1, 7], 3)),
            *(Shift(1, 6), Shift(5, 6), Delay(20), Clock(24), Clock(24, 6, pace=6), Clock(7, first=3)),
            *(BitSequence(0b1011, 7, 6), BitSequence(0b1011, 7, 6, tap=12), Memory(0b1011, 8, 6, write=True)),
        ]

        circuits = [alone(element) for element in elements]
        with ThreadPoolExecutor(6) as pool:
            for circuit, wrong in zip(circuits, pool.map(compare, circuits), strict=True):
                is_ok(wrong, '', circuit.name)

with subtest('Elements that do not work in the same ticks'):
    if not shutil.which('iverilog') or not shutil.which('vvp'):
        skip('no iverilog', 1)
    else:
        # The bits need 6 generations, the flip-flop 4 and the clock 24, so a tick has 2.
        mixed = Circuit('Mixed')
        slow = mixed.add(Clock(24))
        fast = mixed.add(BitSequence(0b1011, 7, 6))
        both, turns, lamp = mixed.add(Or), mixed.add(FlipFlopT), mixed.add(Lamp)
        slow.Y >> both.A
        fast.Q >> both.B
        slow.Y >> turns.T
        slow.Y >> lamp.A
        for name, source in (('Both', both.Y), ('Turns', turns.Q), ('Lit', lamp.Y)):
            source >> mixed.add_output(name)
        is_ok(compare(mixed), '', 'a clock and bits')
        like_ok(to_verilog_model(mixed), r'wire tick_12 = turn_12 == 0;', 'the clock works once in 12 ticks')
        like_ok(
            to_verilog_model(mixed), r'Mixed_hold #\(\.TICKS\(12\)\)', 'and a lamp that stays lit between two of them'
        )

with subtest('The examples in a simulator of Verilog'):
    if not shutil.which('iverilog') or not shutil.which('vvp'):
        skip('no iverilog', 1)
    else:
        files = sorted(str(file) for file in EXAMPLES.list_tree() if str(file).endswith('circuit.py'))
        files += [
            str(EXAMPLES.child(*name.split('/')))
            for name in (
                *('device/digital-clock/seconds.py', 'sequential/decade-counter/reset.py'),
                *(
                    'device/inception/row.py',
                    'device/inception/loop.py',
                    'device/inception/junction.py',
                    'device/inception/inverter.py',
                ),
            )
        ]
        for file in files:
            for circuit in load_circuits(file):
                is_ok(compare(circuit), '', f'{file.split("/")[-2]}: {circuit.name}')

done_testing()
