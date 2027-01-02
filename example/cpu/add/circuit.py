"""Two registers with an adder between them: a number goes into A, and from there to B, in place of its number or added to it.

     D [tapes] --> +---+                           +-------+      +---+
                   | A | ---> lamps of A --------> | adder | ---> | B | --+--> lamps of B ---> Q
    WA [tape] ---> +---+                +--------> +-------+      +---+   |
                                        |                           ^     |
                                      +---+                         |     |
    ADD [tape] ---------------------> |AND| <-----------------------|-----+
                                      +---+                         |
    WB [tape] ------------------------------------------------------+

    order        WB  WA  ADD  D     A    B
    MOV A,5      0   1   0    5     5    0
    MOV B,A      1   0   0    -     5    5
    MOV A,3      0   1   0    3     3    5
    ADD B,A      1   0   1    -     3    8
    ADD B,A      1   0   1    -     3    11
    MOV A,6      0   1   0    6     6    11
    ADD B,A      1   0   1    -     6    1
    ADD B,A      1   0   1    -     6    7

ADD B,A is B = B + A. The adder is there all the time and adds whatever comes to it. MOV B,A goes through it as well, and is B = 0 + A: the four gates let
the number of B through for ADD only, and nothing on the wires is a 0. So both orders end with the same signal on WB.

B gives a number and takes the sum in the same moment. This works as a flip-flop shows what it had before for one period more, so the adder never sees the new number too early.

17 is too much for four bits, so 11 + 6 gives 1. The bit that is lost would be the carry of the adder, which a processor keeps in a flag.

How it is built in WireWorld:

- The sum has to go all the way around before the next order: from B over the gates and through the adder to B again. This takes 486 generations, and
  so much is between two ticks of the clock. With a faster one the first ADD is still right, and the second one in a row adds to a number that is not complete.

- Each tape has one place for each order, so it is small and goes around once in 8 signals. The clock ticks with every 81st signal, which is 8 times 10 and one more. So at each tick the
  tape has gone around ten times and one place further, and the next order is there. A wheel under a flashing lamp seems to turn slowly in the same way.

- An AND at each of the tapes WB, WA and ADD lets its signal through at the tick only. The tapes of D need none, as A does not look at them without WA.

- The wires that go back from B lie around everything else, two above and two below. They have to get in between the ones of A, out between the ones to the lamps of B, and the signal
  on WB has to get through to B. This takes six crossings, and two more in the gates of B2 and B1, through which the signal of ADD goes on to the next gate.

- From top to bottom the adder gets B3, A3, B2, A2, A1, B1, A0 and B0. In the lower half A and B have changed places, so that what comes around from below is on the outside there too. The
  adder does not mind, as A + B is B + A.
"""

import re
import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import Adder, And, BitSequence, Clock, Cross, CrossAnd, Lamp, Register

PROGRAM = 'MOV A,5; MOV B,A; MOV A,3; ADD B,A; ADD B,A; MOV A,6; ADD B,A; ADD B,A'
BITS = 4
HIGHEST_FIRST = tuple(reversed(range(BITS)))
STEP = 6
# Orders on a tape, and the signals from one tick to the next: some rounds of the tapes and one place more.
ORDERS = 8
TICK = 10 * ORDERS + 1
ROUND = ORDERS * TICK * STEP

# What to do with B, or the number for A.
Order = tuple[str, int | None]


def program(text: str) -> list[Order]:
    """The orders of a text. The last one is repeated when there are not enough."""
    orders: list[Order] = []
    for line in text.strip(' ;').split(';'):
        found = re.fullmatch(r'\s*(?:MOV\s+A\s*,\s*(\d+)|(MOV|ADD)\s+B\s*,\s*A)\s*', line, re.IGNORECASE)
        if not found:
            raise ValueError(f'there is MOV A,<number>, MOV B,A and ADD B,A, but no {line.strip() or "empty order"}')
        number = None if found[1] is None else int(found[1])
        if number is not None and number >= 1 << BITS:
            raise ValueError(f'a register has room for 0 to {(1 << BITS) - 1}, not for {number}')
        orders.append(('MOV', number) if found[2] is None else (found[2].upper(), None))
    if len(orders) > ORDERS:
        raise ValueError(f'there is room for {ORDERS} orders, not {len(orders)}')
    return orders + orders[-1:] * (ORDERS - len(orders))


def tape(signals: list[bool]) -> BitSequence:
    """A loop with one of these signals in each place."""
    return BitSequence(signals, ORDERS, STEP)


def processor(name: str, orders: list[Order]) -> Circuit:
    """The tapes and the clock at the left, then the register A, the adder, and the register B, whose number goes back around all of it."""
    circuit = Circuit(name, period=STEP)
    clock = circuit.add(Clock(TICK * STEP, pace=STEP), at=(95, 37))
    write_b = circuit.add(tape([number is None for _, number in orders]), at=(44, 22), orientation='r90')
    write_a = circuit.add(tape([number is not None for _, number in orders]), at=(51, 49), orientation='m180')
    add = circuit.add(tape([what == 'ADD' for what, _ in orders]), at=(20, 53), orientation='m0')
    d3, d2, d1, d0 = (
        circuit.add(tape([bool((number or 0) >> bit & 1) for _, number in orders]), at=at, orientation=orientation)
        for bit, at, orientation in (
            (3, (39, 66), 'm0'),
            (2, (2, 104), 'm180'),
            (1, (58, 110), 'r270'),
            (0, (5, 120), 'm180'),
        )
    )
    now_b = circuit.add(And, at=(128, 7), orientation='r270')
    now_a = circuit.add(And, at=(120, 76), orientation='m0')
    now_add = circuit.add(And, at=(0, 83), orientation='m0')

    a = circuit.add(Register(BITS), at=(152, 73))
    adder = circuit.add(Adder(BITS), at=(305, 57), orientation='m180')
    b = circuit.add(Register(BITS), at=(369, 49))
    circuit.ground(adder.CarryIn)

    # The gates in the ways back from B.
    gate3 = circuit.add(And, at=(279, 20), orientation='m180')
    gate2 = circuit.add(CrossAnd, at=(250, 0), orientation='r90')
    gate1 = circuit.add(CrossAnd, at=(249, 129), orientation='m180')
    gate0 = circuit.add(And, at=(277, 121), orientation='r180')
    # The order for B across two of the ways back, two of these across wires of A, and two across the wires to the lamps of B.
    order2 = circuit.add(Cross, at=(248, 23))
    order3 = circuit.add(Cross, at=(279, 33))
    over = circuit.add(Cross, at=(272, 52))
    under = circuit.add(Cross, at=(263, 98))
    back_over = circuit.add(Cross, at=(445, 39), orientation='r180')
    back_under = circuit.add(Cross, at=(433, 109))

    lamps_a = [
        circuit.add(Lamp(2), at=at, orientation=orientation)
        for at, orientation in (((216, 51), 'm0'), ((244, 67), 'r180'), ((241, 86), 'r0'), ((236, 110), 'r180'))
    ]
    lamps_b = [
        circuit.add(Lamp(2), at=at, orientation=orientation)
        for at, orientation in (((460, 43), 'r0'), ((460, 64), 'r0'), ((460, 94), 'r0'), ((460, 119), 'r0'))
    ]
    a3, a2, a1, a0 = lamps_a
    ends = [
        circuit.add_output(f'Q{bit}', at=(480, lamp.Y.at[1])) for bit, lamp in zip(HIGHEST_FIRST, lamps_b, strict=True)
    ]

    for sequence, text in (
        (write_b, 'WB'),
        (write_a, 'WA'),
        (add, 'ADD'),
        (d3, 'D3'),
        (d2, 'D2'),
        (d1, 'D1'),
        (d0, 'D0'),
    ):
        circuit.add_label(text, at=sequence)
    for name_, lamps in (('A', lamps_a), ('B', lamps_b)):
        for bit, lamp in zip(HIGHEST_FIRST, lamps, strict=True):
            circuit.add_label(f'{name_}{bit}', at=lamp)
    for bit, end in zip(HIGHEST_FIRST, ends, strict=True):
        circuit.add_label(f'Q{bit}', at=end)
    for part, text in ((clock, 'CLOCK'), (a, 'A'), (adder, 'ADDER'), (b, 'B')):
        circuit.add_label(text, at=part)

    for bit, sequence in zip(HIGHEST_FIRST, (d3, d2, d1, d0), strict=True):
        sequence.Q >> a.ports[f'D{bit}']
    for bit, lamp in zip(HIGHEST_FIRST, lamps_a, strict=True):
        a.ports[f'Q{bit}'] >> lamp.A
    a2.Y >> adder.A2
    a1.Y >> adder.B1

    order2.Y >> over.A
    a3.Y >> over.B
    over.Z >> adder.A3
    over.Y >> adder.B2
    a0.Y >> under.A
    gate1.Y >> under.B
    under.Y >> adder.B0
    under.Z >> adder.A1
    order3.Y >> adder.B3
    gate0.Y >> adder.A0
    for bit in HIGHEST_FIRST:
        adder.ports[f'S{bit}'] >> b.ports[f'D{bit}']

    b.Q3 >> back_over.A
    b.Q2 >> back_over.B
    b.Q1 >> back_under.A
    b.Q0 >> back_under.B
    for source, lamp in zip((back_over.Y, b.Q2, b.Q1, back_under.Z), lamps_b, strict=True):
        source >> lamp.A
    b.Q3 >> gate3.B
    back_over.Z >> gate2.B
    b.Q0 >> gate0.B
    back_under.Y >> gate1.B
    gate2.Y >> order2.A
    gate3.Y >> order3.A

    for sequence, now in ((add, now_add), (write_a, now_a), (write_b, now_b)):
        sequence.Q >> now.A
        clock.Y >> now.B
    now_a.Y >> a.W
    now_b.Y >> order2.B
    order2.Z >> order3.B
    order3.Z >> b.W
    now_add.Y >> gate2.A
    gate2.Z >> gate3.A
    now_add.Y >> gate1.A
    gate1.Z >> gate0.A
    for lamp, end in zip(reversed(lamps_b), reversed(ends), strict=True):
        lamp.Y >> end
    return circuit


def results(circuit: Circuit) -> list[int]:
    """The number in B after each order of the first round."""
    delays = circuit.element.variants[0].delay
    numbers = [0] * ORDERS
    for bit in range(BITS):
        # Two of the bits leave from a crossing on their way back, and are counted from an earlier signal there.
        late = (max(delays.values()) - delays[f'Q{bit}']) // STEP
        shown = circuit.simulate().word(f'Q{bit}', ROUND // STEP + late, STEP)
        for order in range(ORDERS):
            # The last moment before the next order.
            numbers[order] |= (shown >> (order * TICK + TICK - 1 + late) & 1) << bit
    return numbers


circuit = processor('Add', program(PROGRAM))

if __name__ == '__main__':
    opts = GetOpt().option('program|p=s', default=PROGRAM).parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(f"Usage: circuit.py [-p '<1 to {ORDERS} orders, as MOV A,5; MOV B,A; ADD B,A>']")
    try:
        orders = program(opts.program)
    except ValueError as error:
        raise SystemExit(f'circuit.py: {error}') from None

    circuit = processor('Add', orders)
    for (what, number), result in zip(orders, results(circuit), strict=True):
        text = f'{what} {"B,A" if number is None else f"A,{number}"}'
        print(f'{text:9}B = {result}')
