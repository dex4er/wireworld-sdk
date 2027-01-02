import re
from typing import Any

from Pyjo.Test import *

from wirematrix import ElementError, Entity, Input, Output, Period, Shape, Variant
from wirematrix.element import write_class
from wirematrix.library import Nand, Xor

xor = Entity(Xor).element.variants[0]


class Pair:
    A: Input
    Carry: Output
    B: Input
    Sum: Output
    count: int

    shapes = [
        Shape(
            '+++++\nA####\n+++++\nB####\n+++++',
            delay={'Sum': 3, 'Carry': 2},
            at={'Sum': (4, 1), 'Carry': (4, 3)},
        )
    ]

    def logic(self) -> None:
        self.Sum = self.A != self.B
        self.Carry = self.A and self.B


pair = Entity(Pair)


def variant(diagram: str, inputs: str, outputs: str, **facing: str) -> Variant:
    return Shape(diagram, delay=0, facing=facing).variant(list(inputs), list(outputs))


def written(shape: Variant) -> Variant:
    """The shape of a class made of the source that is written for it."""
    names: dict[str, Any] = {'__name__': __name__}
    exec(write_class('Written', shape, ['pass']), names)
    return Entity(names['Written']).element.variants[0]


with subtest('Cells of a diagram'):
    shape = variant('+@*#Y\n. +..', '', 'Y', Y='E')
    is_deeply_ok(dict(shape.cells), {(1, 0): 1, (2, 0): 2, (3, 0): 3, (4, 0): 3}, 'states')
    is_deeply_ok(set(shape.reserved), {(0, 0), (2, 1)}, 'reserved cells')
    indented = """
        +@*#Y
        . +..
        """
    ok(variant(indented, '', 'Y', Y='E') == shape, 'indented as the code')

with subtest('Ports'):
    is_ok(xor.inputs['A'].at, (2, 0), 'place of A')
    is_ok(xor.inputs['A'].facing, (0, -1), 'A faces north')
    is_ok(xor.outputs['Y'].facing, (1, 0), 'Y faces east')

with subtest('Wrong ports'):
    shapes: list[tuple[Shape, str]] = [
        (Shape('+AA#+', delay=1), 'exactly one cell'),
        (Shape('+###+', delay=1), 'exactly one cell'),
        (Shape('++A++\n++#++\n+++++', delay=1, at={'A': (2, 5)}), 'no conductor'),
        (Shape('+++++\n+#A#+\n+++++', delay=1), 'inside the diagram'),
        (Shape('A#+\n+++', delay=1), 'in a corner'),
        (Shape('+++\nA#B\n+++', delay=1), 'not a port of the class: B'),
        (Shape('+++\nA#+\n+++', delay=1, facing={'A': 'X'}), 'N, E, S or W'),
        (Shape('+++\nA#+\n+++', delay={'Y': 1}), 'delay must cover'),
    ]
    for wrong_shape, message in shapes:
        throws_ok(lambda: wrong_shape.variant(['A'], []), re.compile(message), message)
    throws_ok(lambda: shapes[0][0].variant(['A'], []), ElementError, 'class')

with subtest('Class of an element'):
    is_ok(pair.element.name, 'Pair', 'its name')
    is_deeply_ok((list(pair.input), list(pair.output)), (['A', 'B'], ['Carry', 'Sum']), 'ports with directions')
    is_deeply_ok(pair.element.variants[0].delay, {'Sum': 3, 'Carry': 2}, 'delays by names')

    class Empty:
        def logic(self) -> None:
            pass

    throws_ok(lambda: Entity(Empty), re.compile('Empty has no shapes'), 'without shapes')

    class Wrong(Pair):
        shapes = [*Pair.shapes, Shape('A#', delay=1)]

    throws_ok(lambda: Entity(Wrong), re.compile('Wrong, shape 1: '), 'an error tells which shape')

with subtest('Period'):
    for text, period in ((4, Period(4, 4)), ('4', Period(4, 4)), ('5+', Period(5)), ('4-6', Period(4, 6))):
        is_ok(Period.parse(text), period, f'period {text}')
        is_ok(str(period), str(text), f'{text} as a text')
        shape = Shape('+A#Y+', delay=2, period=text, facing={'A': 'W', 'Y': 'E'}).variant(['A'], ['Y'])
        is_ok(written(shape), shape, f'period {text} in a class')
    is_deeply_ok([n for n in range(10) if n in Period(4, 6)], [4, 5, 6], 'range')
    is_deeply_ok([n in Period(5) for n in (4, 5, 500)], [False, True, True], 'without an end')
    wrong: list[Any] = ['', 'fast', '+5', '6-4', '0', -3, 4.5]
    for text in wrong:
        throws_ok(lambda: Period.parse(text), ElementError, f'wrong one: {text}')
    ring = '.@##..\n*...#Y\n.###..'
    wrong_clock = Shape(ring, delay=4, period='8+')
    throws_ok(lambda: wrong_clock.variant([], ['Y']), re.compile('is a clock'), 'a clock with a range')
    ok(Shape(ring, delay=4, period=8).variant([], ['Y']).clocked, 'clocked')
    started = Shape('+A#@Y+', delay=3, period='3+', facing={'A': 'W', 'Y': 'E'}).variant(['A'], ['Y'])
    ok(not started.clocked, 'electrons of the start are not a clock')
    is_deeply_ok([n for n in range(1, 14) if xor.takes(n)], list(range(5, 14)), 'taken by an element')
    nand = Entity(Nand).element.variants[0]
    is_deeply_ok([n for n in range(1, 14) if nand.takes(n)], [4, 8, 12], 'taken by one with a clock')

with subtest('Orientations'):
    turned = variant('A#Y\n+++', 'A', 'Y', A='W', Y='E').oriented('r90')
    is_ok(turned.diagram(), '+A\n+#\n+Y', 'rotation is clockwise')
    is_ok(turned.inputs['A'].facing, (0, -1), 'input turned to the north')
    is_ok(turned.outputs['Y'].facing, (0, 1), 'output turned to the south')
    is_ok(len({shape.diagram() for _, shape in xor.orientations()}), 8, 'all are different')

with subtest('Source of a class'):
    ok(written(xor) == xor, 'same definition')
    like_ok(write_class('Xor', xor, ['pass']), r'"{3}\n            \+\+A\+\+\+\+\n', 'the diagram stays readable')
    corner = variant('A#Y\n+++', 'A', 'Y', A='W', Y='E')
    ok(written(corner) == corner, 'facing of ports in corners')
    ok(written(pair.element.variants[0]) == pair.element.variants[0], 'long names of ports')
    hidden = Shape('+++\nA#@\n+++', delay=2, at={'Y': (2, 1)}).variant(['A'], ['Y'])
    ok(written(hidden) == hidden, 'an electron on a port')
    throws_ok(lambda: write_class('gate-XOR', xor, ['pass']), re.compile('cannot be a name'), 'not a name')

done_testing()
