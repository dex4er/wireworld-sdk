"""Two registers and a program of MOV orders: a number goes into A, and from A to B.

    WB [tape] ------------------------------+
    WA [tape] ---> +---+                    +---> +---+
                   | A | ---> lamps of A -------> | B | ---> lamps of B ---> Q
     D [tapes] --> +---+                          +---+

    order        WB  WA  D      A    B
    MOV A,5      0   1   5      5    0
    MOV B,A      1   0   -      5    5
    MOV A,12     0   1   12     12   5
    MOV A,3      0   1   3      3    5
    MOV B,A      1   0   -      3    3
    MOV A,10     0   1   10     10   3
    MOV B,A      1   0   -      10   10
    MOV A,0      0   1   0      0    10

MOV is the simplest order of a processor. Nothing is calculated, and in spite of its name nothing is moved either: A keeps its number, and B
has a copy of it. The wires from A to B are there all the time, and the number of A is always on them. The order is only the signal that tells B to look.

An order is written with its target first, as Intel does it: MOV B,A is B = A.

How it is built in WireWorld:

- A tape is a loop of wire with 16 places for each of the 8 orders, and only one of them may have an electron. So each signal comes once, and then there is silence, in
  which the lamps have time to change.

- The way through both registers to the lamps of B is longer than the one to the lamps of A. So an order for A has its signals 14 places later than an order for B, and you
  see the numbers change one after another, in the order of the program. The registers themselves could take an order in each place.

- The number on D is there for a single signal too. This is enough, as W of A comes in the same one. A moment later the wires are empty, and only the register knows the number.

- A register gives a signal for each 1 every 6 generations, for as long as it has the number. So its wires are full of electrons, and its lamps stay lit.

- All the tapes start at the same moment and are equally long, so WA and D come to the register together.
"""

import re
import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import BitSequence, Lamp, Register

PROGRAM = 'MOV A,5; MOV B,A; MOV A,12; MOV A,3; MOV B,A; MOV A,10; MOV B,A; MOV A,0'
BITS = 4
HIGHEST_FIRST = tuple(reversed(range(BITS)))
STEP = 6
# Orders on a tape, and the signals from one to the next.
ORDERS, TICK = 8, 16
# The place of an order for A within its time. An order for B has the first one.
LATE = 14
PLACES = ORDERS * TICK
ROUND = PLACES * STEP

# The target, and the number when there is one.
Order = tuple[str, int | None]


def program(text: str) -> list[Order]:
    """The orders of a text. The last one is repeated when there are not enough."""
    orders: list[Order] = []
    for line in text.strip(' ;').split(';'):
        found = re.fullmatch(r'\s*MOV\s+(?:A\s*,\s*(\d+)|B\s*,\s*A)\s*', line, re.IGNORECASE)
        if not found:
            raise ValueError(f'there is MOV A,<number> and MOV B,A, but no {line.strip() or "empty order"}')
        number = None if found[1] is None else int(found[1])
        if number is not None and number >= 1 << BITS:
            raise ValueError(f'a register has room for 0 to {(1 << BITS) - 1}, not for {number}')
        orders.append(('B', None) if number is None else ('A', number))
    if len(orders) > ORDERS:
        raise ValueError(f'there is room for {ORDERS} orders, not {len(orders)}')
    return orders + orders[-1:] * (ORDERS - len(orders))


def tape(signals: list[bool], late: int = 0) -> BitSequence:
    """A loop with one of these signals in each order, at its beginning or so many places later."""
    return BitSequence([on << late for on in signals], PLACES, STEP, width=TICK)


def processor(name: str, orders: list[Order]) -> Circuit:
    """The tapes at the left, then the register A with its lamps, and the register B with its own."""
    circuit = Circuit(name, period=STEP)
    write_b = circuit.add(tape([target == 'B' for target, _ in orders]), at=(0, 0))
    write_a = circuit.add(tape([target == 'A' for target, _ in orders], LATE), at=(0, 32))
    # From the highest bit, as in the registers.
    data = [
        circuit.add(tape([bool((number or 0) >> bit & 1) for _, number in orders], LATE), at=(0, 64 + 32 * row))
        for row, bit in enumerate(HIGHEST_FIRST)
    ]
    a = circuit.add(Register(BITS), at=(62, 89))
    b = circuit.add(Register(BITS), at=(164, 49))

    lamps_a = [circuit.add(Lamp(2), at=(140, 59 + 24 * row)) for row in range(BITS)]
    lamps_b = [circuit.add(Lamp(2), at=(238, 37 + 24 * row)) for row in range(BITS)]
    ends = [circuit.add_output(f'Q{bit}', at=(263, 38 + 24 * row)) for row, bit in enumerate(HIGHEST_FIRST)]

    for row, text in enumerate(('WB', 'WA', *(f'D{bit}' for bit in HIGHEST_FIRST))):
        circuit.add_label(text, at=(-9, 12 + 32 * row), of=(write_b, write_a, *data)[row])
    for name, lamps in (('A', lamps_a), ('B', lamps_b)):
        for bit, lamp in zip(HIGHEST_FIRST, lamps, strict=True):
            x, y = lamp.at
            circuit.add_label(f'{name}{bit}', at=(x + 16, y + 12), of=lamp)
    for bit, end in zip(HIGHEST_FIRST, ends, strict=True):
        x, y = end.at
        circuit.add_label(f'Q{bit}', at=(x - 8, y - 7), of=end)
    circuit.add_label('A', at=(92, 85), of=a)
    circuit.add_label('B', at=(194, 45), of=b)

    write_a.Q >> a.W
    for bit, sequence in zip(HIGHEST_FIRST, data, strict=True):
        sequence.Q >> a.ports[f'D{bit}']
    for bit, lamp in zip(HIGHEST_FIRST, lamps_a, strict=True):
        a.ports[f'Q{bit}'] >> lamp.A
    for bit, lamp in zip(HIGHEST_FIRST, lamps_a, strict=True):
        lamp.Y >> b.ports[f'D{bit}']
    write_b.Q >> b.W
    for bit, lamp in zip(HIGHEST_FIRST, lamps_b, strict=True):
        b.ports[f'Q{bit}'] >> lamp.A
    for lamp, end in zip(lamps_b, ends, strict=True):
        lamp.Y >> end
    return circuit


def results(circuit: Circuit) -> list[int]:
    """The number in B after each order of the first round."""
    numbers = [0] * ORDERS
    for bit in range(BITS):
        shown = circuit.simulate().word(f'Q{bit}', PLACES, STEP)
        for order in range(ORDERS):
            # The last moment before the next order.
            numbers[order] |= (shown >> (order * TICK + TICK - 1) & 1) << bit
    return numbers


circuit = processor('Mov', program(PROGRAM))

if __name__ == '__main__':
    opts = GetOpt().option('program|p=s', default=PROGRAM).parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(f"Usage: circuit.py [-p '<1 to {ORDERS} orders, as MOV A,5; MOV B,A>']")
    try:
        orders = program(opts.program)
    except ValueError as error:
        raise SystemExit(f'circuit.py: {error}') from None

    circuit = processor('Mov', orders)
    for (target, number), result in zip(orders, results(circuit), strict=True):
        text = f'MOV {target},{"A" if number is None else number}'
        print(f'{text:10}B = {result}')
