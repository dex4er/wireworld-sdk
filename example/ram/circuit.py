"""The memory of ram.py at work. Its orders are on four tapes, and it writes four numbers and reads them in another order.

    A1 [tape] ---> +--------+
    A0 [tape] ---> |        |
     W [tape] ---> |  RAM   | ---> Q
     D [tape] ---> |        |
                   +--------+

    order    1    2    3     4    5    6    7    8
             0=5  1=9  2=12  3=3  3    1    0    2
    A1       0    0    1     1    1    0    0    1
    A0       0    1    0     1    1    1    0    0
    W        1    1    1     1    0    0    0    0
    D        5    9    12    3    -    -    -    -

"0=5" is the order to put 5 into the cell 0, and "3" to read the cell 3. After the last one it all begins anew. In the second round the memory gets the same numbers again, so
nothing changes in the cells, and you can read them in their loops: an electron is a 1, and there are 4 places.

Who gives orders like these to a memory, one after another, is a processor. This one is the simplest that there can be: a list that goes around. Looms and barrel organs
had such lists, on cards and on cylinders with pins. It cannot do anything else in between, as it never looks at what comes out of the memory.

How it is built in WireWorld:

- A tape is a loop of wire with 32 places, 4 for each of the 8 orders. The address and W are the same for all the 4 places, and D has the bits of the number, with the lowest one first.

- All the tapes start at the same moment, and they are equally long. So the four parts of an order always come together.

- The lamps show W and Q. What comes out on Q belongs to an order from about 40 signals ago, as it takes so long to get through the memory. So the lamp READ is not dark while the numbers
  are written: the old ones come out then.
"""

import sys

from Pyjo.GetOpt import GetOpt
from ram import BITS, STEP, ram
from store import parse

from wireworld import Circuit
from wireworld.library import Lamp, Memory

PROGRAM = '0=5,1=9,2=12,3=3,3,1,0,2'
# Orders on a tape, and the time for all of them.
ORDERS = 8
PLACES = ORDERS * BITS
ROUND = PLACES * STEP

Order = tuple[int, int | None]


def program(text: str) -> list[Order]:
    """The orders of a text. The last one is repeated when there are not enough."""
    orders = [parse(order) for order in text.split(',')]
    if len(orders) > ORDERS:
        raise ValueError(f'there is room for {ORDERS} orders, not {len(orders)}')
    return orders + orders[-1:] * (ORDERS - len(orders))


def tape(words: list[int]) -> Memory:
    """A loop with these numbers, one after another."""
    return Memory(sum(word << place * BITS for place, word in enumerate(words)), PLACES, STEP)


def computer(name: str, orders: list[Order]) -> Circuit:
    """The memory with the tapes at the left, and with a lamp for the order to write and one for the numbers."""
    circuit = Circuit(name, period=STEP)
    memory = circuit.add(ram('Cells'), at=(70, 0))
    all_ones = (1 << BITS) - 1
    a1 = circuit.add(tape([all_ones * (cell >> 1) for cell, _ in orders]), at=(0, -16))
    a0 = circuit.add(tape([all_ones * (cell & 1) for cell, _ in orders]), at=(0, 10))
    write = circuit.add(tape([all_ones * (number is not None) for _, number in orders]), at=(0, 36))
    data = circuit.add(tape([number or 0 for _, number in orders]), at=(0, 79))

    a1.Q >> memory.A1
    a0.Q >> memory.A0
    data.Q >> memory.D

    writing = circuit.add(Lamp(2), at=(40, 49))
    shown = circuit.add(Lamp(2), at=(230, 59))

    write.Q >> writing.A
    writing.Y >> memory.W
    memory.Q >> shown.A
    end = circuit.add_output('Q', at=(250, 60))
    shown.Y >> end

    for text, part in (('A1', a1), ('A0', a0), ('W', write), ('D', data), ('WRITE', writing), ('READ', shown)):
        circuit.add_label(text, part)
    circuit.add_label('Q', end)
    return circuit


def answers(circuit: Circuit) -> list[int]:
    """The numbers that come out for the orders of the second round."""
    start = ROUND + circuit.element.variants[0].delay['Q']
    simulation = circuit.simulate()
    simulation.run(start + ROUND)
    ones = {(time - start) // STEP for time in simulation.history['Q']}
    return [sum((order * BITS + place in ones) << place for place in range(BITS)) for order in range(ORDERS)]


circuit = computer('Ram', program(PROGRAM))

if __name__ == '__main__':
    opts = GetOpt().option('program|p=s', default=PROGRAM).parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(f'Usage: circuit.py [-p <1 to {ORDERS} orders, as {PROGRAM}>]')
    try:
        orders = program(opts.program)
    except ValueError as error:
        raise SystemExit(f'circuit.py: {error}') from None

    circuit = computer('Ram', orders)
    for (cell, number), answer in zip(orders, answers(circuit), strict=True):
        print(f'cell {cell} has {answer}' if number is None else f'cell {cell} gets {number}')
