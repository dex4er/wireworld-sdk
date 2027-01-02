import re
from html import unescape

import Pyjo.DOM
from Pyjo.File import curfile, tempdir
from Pyjo.Test import *

from wirematrix import Circuit, Entity, Wire, render_entity
from wirematrix.circuit import Label, Part
from wirematrix.element import DIRECTIONS
from wirematrix.library import And, BitSequence, Cross, Delay, FlipFlopT, Lamp, Not, Register, Xor
from wirematrix.project import load_circuits
from wirematrix.svg import WIRE, Drawing, broken, straight, to_svg

type Point = tuple[float, float]

EXAMPLES = curfile().dirname().sibling('example')


def texts(svg: str, kind: str = '') -> list[str]:
    """What is written there, in the order of the alphabet."""
    return sorted(Pyjo.DOM.new(svg).find(f'text{kind}').map(lambda text: str(text.text)).to_list())


def count(svg: str, selector: str) -> int:
    return len(Pyjo.DOM.new(svg).find(selector).to_list())


def wires(svg: str) -> dict[str, list[Point]]:
    """The turns of each line, by what it tells about itself before the first comma and the number of generations."""
    found: dict[str, list[Point]] = {}
    for points, title in re.findall(r'<polyline class="wire" points="(.*?)"><title>(.*?)</title>', svg):
        xy = numbers(points)
        found[re.sub(r', \d+ generations$', '', unescape(title))] = list(zip(xy[::2], xy[1::2], strict=True))
    return found


def middle(circuit: Circuit, at: tuple[int, int]) -> Point:
    """Where the middle of a cell is drawn."""
    return (at[0] - circuit.corner[0] + 0.5, at[1] - circuit.corner[1] + 0.5)


def numbers(text: str) -> list[float]:
    return [float(number) for number in re.findall(r'-?[\d.]+', text)]


with subtest('Lines and words'):
    is_deeply_ok(list(straight([(0, 0), (1, 0), (2, 0), (3, 1), (4, 2)])), [(0, 0), (2, 0), (4, 2)], 'only the turns')
    is_deeply_ok(list(straight([(0, 0)])), [(0, 0)], 'a single cell')
    is_deeply_ok(list(broken('Xor')), [['Xor']], 'a word stays whole')
    is_deeply_ok(
        list(broken('FlipFlopJK (8)')),
        [['FlipFlopJK (8)'], ['FlipFlop', 'JK (8)'], ['FlipFlop', 'JK', '(8)']],
        'a name in up to three lines',
    )

with subtest('A circuit'):
    circuit = Circuit('A & B')
    xor, last = circuit.add(Xor, at=(20, 10)), circuit.add(Lamp(2), at=(50, 10))
    lonely = circuit.add(Not, at=(60, 26))
    circuit.add_input('A') >> xor.A
    circuit.add_input('B') >> xor.B
    xor.Y >> last.A
    xor.Y >> lonely.A
    last.Y >> circuit.add_output('Sum')
    circuit.add_label('SUM', at=circuit.pins['Sum'])
    circuit.add_label('L', at=last)
    circuit.add_label('TITLE', at=(20, 60))
    svg = to_svg(circuit)
    like_ok(svg, r'<title>A &amp; B</title>', 'the name')
    is_deeply_ok(texts(svg, '.pin'), ['A', 'B', 'Sum'], 'pins')
    is_deeply_ok(texts(svg, '.label'), ['TITLE'], 'a label in its own place, but none that repeats a pin')
    ok('L' in texts(svg), 'and the one of a lamp in it')
    is_ok(count(svg, 'circle.lamp'), 1, 'a lamp is round')
    is_ok(count(svg, 'rect.element'), 2, 'the others are boxes')
    lines = wires(svg)
    way = lines['A >> Xor.A']
    is_deeply_ok(
        (way[0], way[-1]),
        (middle(circuit, circuit.pins['A'].at), middle(circuit, xor.A.at)),
        'a wire goes from the pin to the port',
    )
    is_deeply_ok(
        lines['Lamp, A to Y'], [middle(circuit, last.A.at), middle(circuit, last.Y.at)], 'and on behind the lamp'
    )
    is_ok(count(svg, 'circle.end'), 3 + 1, 'a dot on each output, and one where the wires part')
    like_ok(svg, rf'\.wire \{{ fill: none; stroke: {WIRE};', 'a wire has the colour of a wire')

with subtest('What signals go through'):
    circuit = Circuit('Crossing')
    cross = circuit.add(Cross, at=(20, 0), variant=0)
    circuit.add_input('A') >> cross.A
    circuit.add_input('B') >> cross.B
    cross.Y >> circuit.add_output('Y')
    cross.Z >> circuit.add_output('Z')
    circuit.add_label('CROSS', at=cross)
    svg = to_svg(circuit)
    ok({'Cross, A to Y', 'Cross, B to Z'} <= wires(svg).keys(), 'a crossing has two lines')
    is_deeply_ok(texts(svg), ['A', 'B', 'Y', 'Z'], 'and no name, as one sees what it is')

    circuit = Circuit('Wires')
    wire = circuit.add(Wire([(0, 0), (1, 0), (2, 1), (3, 1)]), at=(10, 10), orientation='r90')
    delay = circuit.add(Delay(40), at=(30, 10))
    circuit.add_input('A') >> wire.A
    wire.Y >> delay.A
    svg = to_svg(circuit)
    is_ok(count(svg, 'rect.element'), 1, 'a wire has no box, but a delay has')
    way = wires(svg)['Wire']
    is_deeply_ok(
        (way[0], way[-1]),
        (middle(circuit, wire.A.at), middle(circuit, wire.Y.at)),
        'it is turned with the element',
    )

with subtest('Names'):
    circuit = Circuit('Names')
    register = circuit.add(Register(4), at=(0, 0))
    circuit.add_label('ACCUMULATOR', at=register)
    data = circuit.add(BitSequence(5, 8, 6), at=(0, 80))
    circuit.add_label('D', at=data)
    small = circuit.add(FlipFlopT, at=(40, 90), variant=1)
    circuit.add_label('4', at=small)
    gate = circuit.add(And, at=(60, 90))
    for port in (register.W, register.D3, register.D2, register.D1, register.D0):
        circuit.add_input(f'To{port.name[-2:].strip(".")}') >> port
    data.Q >> small.T
    data.Q >> gate.A
    small.Q >> gate.B
    svg = to_svg(circuit)
    found = texts(svg)
    ok({'D0', 'D1', 'D2', 'D3', 'W', 'Q3'} <= set(found), 'the ports of a large element')
    ok('D' in found and 'BitSequence' not in found, 'data have only their label')
    ok({'T', '4'} <= set(found), 'a small flip-flop has its letters, and its label beside it')
    ok(any(text.startswith('And') for text in found), 'a gate has its name')
    is_ok(len([text for text in found if 'ACCUMULATOR' in text]), 1, 'each label is there once')

with subtest('Names that are close to each other'):
    multiplexer = next(
        one for one in load_circuits(EXAMPLES.child('basic', 'multiplexer', 'textbook.py')) if one.name == 'Textbook'
    )
    found = re.findall(r'<text x="(.*?)" y="(.*?)" font-size="(.*?)" class="pin">(.*?)<', to_svg(multiplexer))
    pins = {name: (float(y), float(size)) for _, y, size, name in found}
    ok(abs(pins['A'][0] - pins['S'][0]) > pins['A'][1] * 0.72, 'two pins are not written over each other')
    flip_flop = load_circuits(EXAMPLES.child('sequential', 'flip-flop', 'circuit.py'))[0]
    is_ok(len([text for text in texts(to_svg(flip_flop)) if 'RS' in text]), 1, 'a label that says the same is left out')

with subtest('Displays'):
    for circuit in load_circuits(EXAMPLES.child('device', 'seven-segment', 'circuit.py')):
        is_ok(count(to_svg(circuit), 'rect.lamp'), 7, 'the bars')

with subtest('Nested circuits'):
    for orientation in ('r0', 'r90', 'm0', 'm270'):
        inner = Circuit('Inner')
        gate = inner.add(Xor, at=(8, 2))
        inner.add_input('A') >> gate.A
        inner.add_input('B') >> gate.B
        gate.Y >> inner.add_output('Y')
        outer = Circuit('Outer')
        part = outer.add(inner, at=(5, 7), orientation=orientation)
        for name in 'AB':
            facing = next(side for side, way in DIRECTIONS.items() if way == part.variant.ports[name].facing)
            outer.add_input(f'In{name}', facing=facing) >> part.ports[name]
        drawing = Drawing(outer)
        svg = to_svg(outer)
        lines = wires(svg)
        x0, y0, x1, y1 = drawing.places[part]
        is_deeply_ok(
            [lines['A >> Xor.A'][0], lines['B >> Xor.B'][0], lines['Xor.Y >> Y'][-1]],
            [middle(outer, part.ports[name].at) for name in 'ABY'],
            f'the wires of a frame that is turned by {orientation} end at its ports',
        )
        box = drawing.places[gate]
        ok(x0 <= box[0] and y0 <= box[1] and box[2] <= x1 and box[3] <= y1, 'the elements are in it')
        ok('Inner' in texts(svg), 'and it has a name')

with subtest('Names of frames'):
    inverter = next(
        one for one in load_circuits(EXAMPLES.child('device', 'inception', 'inverter.py')) if one.name == 'Inverter'
    )
    drawing = Drawing(inverter)
    list(drawing.lines())
    boxes = [
        box for what, box in drawing.places.items() if isinstance(what, Part) and not isinstance(what.entity, Circuit)
    ]
    hidden: list[str] = []
    for text, box, below in drawing.frames:
        x, y = map(float, re.findall('x="(.*?)" y="(.*?)"', drawing.title(text, box, below))[0])
        if any(left < x < right and top < y < bottom for left, top, right, bottom in boxes):
            hidden.append(text)
    is_ok(len(drawing.frames), 16, 'each cell of the inverter has a frame')
    is_deeply_ok(hidden, [], 'no name is over an element')

with subtest('Files'), tempdir() as directory:
    alone = render_entity(Entity(Xor), directory.child('xor.svg')).slurp('UTF-8') or ''
    is_deeply_ok(texts(alone, '.pin'), ['A', 'B', 'Y'], 'an element alone has its ports as pins')
    for example in ('device/dice', 'device/kitt', 'cpu/program', 'network/ping'):
        for circuit in load_circuits(EXAMPLES.child(*example.split('/'), 'circuit.py')):
            drawing = Drawing(circuit)
            svg = '\n'.join(drawing.lines())
            written = ' '.join(texts(svg)).lower()
            labels = [what.text for what in drawing.places if isinstance(what, Label)]
            lost = [word for label in labels for word in label.split() if word.lower() not in written]
            is_deeply_ok(lost, [], f'all the labels of {circuit.name}')
            left, top, width, height = numbers(re.findall('viewBox="(.*?)"', svg)[0])
            outside = [
                (x, y)
                for way in wires(svg).values()
                for x, y in way
                if not (left < x < left + width and top < y < top + height)
            ]
            is_deeply_ok(outside, [], 'nothing is outside')

done_testing()
