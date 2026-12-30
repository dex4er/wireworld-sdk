import re
from typing import Any

from Pyjo.File import tempdir
from Pyjo.Test import *
from Pyjo.YAML import load

from wireworld import Element, ElementError, Entity, load_element
from wireworld.element import Variant, dump_element, parse_variant
from wireworld.library import Xor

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
