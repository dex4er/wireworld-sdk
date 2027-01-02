"""The comparator that gets all the bits at once next to the one that gets them one after another. There are no lamps, and letters do not count as cells."""

from four_bits import STEP, comparator
from one_bit import one_bit

from wirematrix import Circuit, Entity, Variant
from wirematrix.font import write
from wirematrix.library import SerialComparator


def cells(circuit: Circuit) -> int:
    return len(circuit.element.variants[0].cells) - sum(len(write(text)) for text, _ in circuit.labels)


def line(bits: int, title: str, count: int, shape: Variant, slots: int) -> str:
    """The bits come in so many slots. When they come one after another, the answer is in the slot behind the last one."""
    after = max(shape.delay.values()) + (slots * STEP if slots > 1 else 0)
    size = f'{shape.width} x {shape.height}'
    return f'{bits:4}  {title:8} {count:7} {size:>10} {after:13} {slots * STEP:14}'


if __name__ == '__main__':
    print('bits  made of    cells       size  answer after  next one after')
    circuit = one_bit('OneBit', lamps=False)
    print(line(1, 'gates', cells(circuit), circuit.element.variants[0], 1))
    serial = next(shape for shape in Entity(SerialComparator).element.variants if shape.takes(STEP))
    for bits in (2, 3, 4):
        circuit = comparator('Chain', bits=bits, lamps=False)
        print(line(bits, 'chain', cells(circuit), circuit.element.variants[0], 1))
        print(line(bits, 'serial', len(serial.cells), serial, bits))
