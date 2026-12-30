import re
from typing import Any

from Pyjo.File import tempdir
from Pyjo.Test import *
from Pyjo.YAML import load

from wireworld import Element, ElementError, Entity, Period, load_element
from wireworld.element import Variant, dump_element, parse_variant
from wireworld.library import Nand, Xor

PORTS = {'in': {'A': {'facing': 'W'}}, 'out': {'Y': {'facing': 'E'}}}
xor = Entity(Xor).element.variants[0]


def variant(diagram: str, inputs: Any, outputs: Any) -> Variant:
    return parse_variant({'diagram': diagram, 'ports': {'in': inputs, 'out': outputs}, 'delay': 0})


with subtest('Cells of a diagram'):
    shape = variant('+@*#Y\n. +..', {}, {'Y': {'facing': 'E'}})
    is_deeply_ok(dict(shape.cells), {(1, 0): 1, (2, 0): 2, (3, 0): 3, (4, 0): 3}, 'states')
    is_deeply_ok(set(shape.reserved), {(0, 0), (2, 1)}, 'reserved cells')

with subtest('Ports'):
    is_ok(xor.inputs['A'].at, (2, 0), 'place of A')
    is_ok(xor.inputs['A'].facing, (0, -1), 'A faces north')
    is_ok(xor.outputs['Y'].facing, (1, 0), 'Y faces east')

with subtest('Wrong ports'):
    for diagram, ports, message in (
        ('+AA#Y', {'in': ['A']}, 'exactly one cell'),
        ('+###+', {'in': ['A']}, 'exactly one cell'),
        ('++A++\n++#++\n+++++', {'in': {'A': [2, 5]}}, 'no conductor'),
        ('+++++\n+#A#+\n+++++', {'in': ['A']}, 'inside the diagram'),
        ('A#+\n+++', {'in': ['A']}, 'in a corner'),
    ):
        data = {'diagram': diagram, 'ports': ports}
        throws_ok(lambda: parse_variant(data), re.compile(message), message)
    throws_ok(lambda: parse_variant({'diagram': '+', 'ports': {'in': ['A']}}), ElementError, 'class')

with subtest('Period'):
    for text, period in ((4, Period(4, 4)), ('4', Period(4, 4)), ('5+', Period(5)), ('4-6', Period(4, 6))):
        is_ok(Period.parse(text), period, f'period {text}')
        is_ok(str(period), str(text), f'{text} as a text')
        shape = parse_variant({'diagram': '+A#Y+', 'ports': PORTS, 'delay': 2, 'period': text})
        is_ok(parse_variant(load(dump_element(Element('Wire', [shape])))['entity'][0]), shape, f'{text} in YAML')
    is_deeply_ok([n for n in range(10) if n in Period(4, 6)], [4, 5, 6], 'range')
    is_deeply_ok([n in Period(5) for n in (4, 5, 500)], [False, True, True], 'without an end')
    wrong: list[Any] = ['', 'fast', '+5', '6-4', '0', -3, 4.5]
    for text in wrong:
        throws_ok(lambda: Period.parse(text), ElementError, f'wrong one: {text}')
    clock = {'diagram': '.@##..\n*...#Y\n.###..', 'ports': {'out': ['Y']}, 'delay': 4}
    throws_ok(lambda: parse_variant(clock | {'period': '8+'}), re.compile('is a clock'), 'a clock with a range')
    ok(parse_variant(clock | {'period': 8}).clocked, 'clocked')
    started = parse_variant({'diagram': '+A#@Y+', 'ports': PORTS, 'delay': 3, 'period': '3+'})
    ok(not started.clocked, 'electrons of the start are not a clock')
    is_deeply_ok([n for n in range(1, 14) if xor.takes(n)], list(range(5, 14)), 'taken by an element')
    nand = Entity(Nand).element.variants[0]
    is_deeply_ok([n for n in range(1, 14) if nand.takes(n)], [4, 8, 12], 'taken by one with a clock')

with subtest('Orientations'):
    west, east = {'A': {'facing': 'W'}}, {'Y': {'facing': 'E'}}
    turned = variant('A#Y\n+++', west, east).oriented('r90')
    is_ok(turned.diagram(), '+A\n+#\n+Y', 'rotation is clockwise')
    is_ok(turned.inputs['A'].facing, (0, -1), 'input turned to the north')
    is_ok(turned.outputs['Y'].facing, (0, 1), 'output turned to the south')
    is_ok(len({shape.diagram() for _, shape in xor.orientations()}), 8, 'all are different')

with subtest('Round trip through YAML'):
    text = dump_element(Element('Xor', [xor]))
    like_ok(text, r'diagram: \|\n', 'the diagram stays readable')
    ok(parse_variant(load(text)['entity'][0]) == xor, 'same definition')
    corner = variant('A#Y\n+++', {'A': {'facing': 'W'}}, {'Y': {'facing': 'E'}})
    text = dump_element(Element('Corner', [corner]))
    ok(parse_variant(load(text)['entity'][0]) == corner, 'same facing of ports in corners')

with subtest('Broken YAML'), tempdir() as directory:
    file = directory.child('broken.yaml').spew('name: [1', 'UTF-8')
    throws_ok(lambda: load_element(file), re.compile(r'broken\.yaml: YAML failed'), 'names the file')

with subtest('Definition in another encoding'), tempdir() as directory:
    file = directory.child('latin.yaml').spew('name: \xe9'.encode('ISO-8859-1'))
    throws_ok(lambda: load_element(file), re.compile('not in UTF-8'), 'message')

done_testing()
