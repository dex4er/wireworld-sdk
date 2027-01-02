"""The multiplexers of the textbooks next to the one of the library, for the same rhythm. There are no letters."""

from four_inputs import gates, tree
from textbook import textbook

from wirematrix import Entity, Variant
from wirematrix.library import Multiplexer


def line(inputs: int, period: int, title: str, shape: Variant) -> str:
    size = f'{shape.width} x {shape.height}'
    return f'{inputs:6} {period:7}  {title:22} {len(shape.cells):6} {size:>8} {shape.delay["Y"]:6}'


if __name__ == '__main__':
    print('inputs  period  made of                 cells     size  delay')
    for period in (6, 4):
        library = next(shape for shape in Entity(Multiplexer).element.variants if shape.takes(period))
        print(line(2, period, 'And, Or, Not', textbook('Textbook', period, labels=False).element.variants[0]))
        print(line(2, period, 'the one of the library', library))
    print(line(4, 6, 'And, Or, Not', gates('Gates', labels=False).element.variants[0]))
    print(line(4, 6, 'three of the library', tree('Tree', labels=False).element.variants[0]))
