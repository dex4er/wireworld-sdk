"""The full adder of two half adders next to the one of nine NOR gates, for the same rhythm. There are no lamps, and letters do not count as cells."""

from circuit import full_adder
from nor import nor_full_adder

from wirematrix.font import write

if __name__ == '__main__':
    print('period  made of         cells       size   Sum  Carry')
    for period in (6, 4):
        for title, make in (('half adders', full_adder), ('NOR', nor_full_adder)):
            circuit = make('Adder', period=period)
            shape = circuit.element.variants[0]
            letters = sum(len(write(text)) for text, _ in circuit.labels)
            size = f'{shape.width} x {shape.height}'
            print(
                f'{period:6}  {title:12} {len(shape.cells) - letters:8} {size:>10} {shape.delay["Sum"]:5} {shape.delay["Carry"]:6}'
            )
