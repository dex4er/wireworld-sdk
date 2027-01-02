"""The adder with lookahead next to the ones whose carry ripples, for the same rhythm. There are no lamps, and letters do not count as cells."""

from circuit import full_adder
from four_bits import BITS
from four_bits import adder as of_full_adders
from lookahead import adder

from wirematrix import Circuit
from wirematrix.font import write


def letters(circuit: Circuit) -> int:
    return sum(len(write(text)) for text, _ in circuit.labels)


if __name__ == '__main__':
    print('period  carry                    cells        size    S0    S1    S2    S3  Carry')
    for period in (6, 4):
        ahead, ripple = adder('Lookahead', True, period), adder('Ripple', False, period)
        whole = of_full_adders('Adder', period, lamps=False)
        # The full adders have labels inside.
        inside = BITS * letters(full_adder('FullAdder', period))
        for title, circuit, hidden in (
            ('lookahead', ahead, 0),
            ('ripple', ripple, 0),
            ('ripple, full adders', whole, inside),
        ):
            shape = circuit.element.variants[0]
            cells = len(shape.cells) - letters(circuit) - hidden
            delays = ''.join(f'{shape.delay[f"S{bit}"]:6}' for bit in range(BITS))
            size = f'{shape.width} x {shape.height}'
            print(f'{period:6}  {title:20} {cells:9} {size:>11} {delays[1:]} {shape.delay["Carry"]:6}')
