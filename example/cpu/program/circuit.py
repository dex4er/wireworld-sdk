"""A program in a memory: a counter says which order is next, the memory gives it, and two registers do it.

                 +------------------------------------+
                 v                                    |
    clock --> counter --> address --> memory --> JMP -+
                                        |
                                        +--> WA, D --> A --> lamps of A --> B --> lamps of B --> Q
                                        +--> WB -------------------------> B

    address   order       JMP WB WA  D           A    B
    0         MOV A,5      0  0  1   0 1 0 1     5    0
    1         MOV B,A      0  1  0   0 0 0 0     5    5
    2         MOV A,12     0  0  1   1 1 0 0     12   5
    3         MOV A,3      0  0  1   0 0 1 1     3    5
    4         MOV B,A      0  1  0   0 0 0 0     3    3
    5         JMP 0        1  0  0   0 0 0 0     3    3
    6         NOP          0  0  0   0 0 0 0
    7         NOP          0  0  0   0 0 0 0

This is the heart of a computer. An order is a word of 7 bits in the memory, and nothing but these bits tells the registers what to do: each of them is a
wire that goes to one place. So there is no part that understands an order. Another program is another memory, and not a single wire changes.

- The counter is called the program counter. It has the address of the order that is done now, and the clock sends it to the next one.

- JMP 0 is an order as the other ones, but its bit goes back to the counter. It opens a gate, and the next tick of the clock comes to R too. So the counter begins
  anew, in place of going on.

- NOP, "no operation", is the word 0. Nobody gets a signal, and so nothing happens. The places of the memory that no order needs have it by themselves.

- Without a jump the counter goes through all the 8 places, and after the last one comes the first one again. This processor never stops.

How it is built in WireWorld:

- In the memory the words go around in loops, and the address decides when to look at them. This takes about 400 generations, a third of the time for an order, and is the longest part of it. In real
  computers it is the same: the processor is faster than its memory.

- The address has to change as a whole. In the counter the carry needs 60 generations for each bit, so the lower bits wait for the highest one in a delay. Without this, the memory could see a 0 on the way
  from 3 to 4. On a display a wrong letter would flash, but a register keeps a wrong number.

- It must not change while the memory looks for it either. So the clock starts LATE periods after the memory, when that one only waits.

- JMP decides about the next tick, not about the one that has brought the order. So its signal goes through a Shift, which makes it belong to the next period. Without it, both would have to meet at the gate, and the
  wire of the clock would be as long as the whole way through the memory.

- The order is there until the next one comes, as electrons that follow each other on the wires. So W of a register is on all the time, and the register takes the same number again and again. This does no harm.

- The columns of the memory answer one after another, from the left to the right. The one that is first is the farthest from the register, and its longer wire makes up for it. So the whole order
  comes at once, and A never takes a number of another one.

- No wires cross. The memory is turned over, with its lowest bit at the left. This puts JMP at the right side, from where it goes up to the counter, and WB at the top of the wires that go to the registers.
"""

import re
import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit
from wirematrix.library import And, Clock, Counter, Delay, Lamp, Register, Rom, Shift

PROGRAM = 'MOV A,5; MOV B,A; MOV A,12; MOV A,3; MOV B,A; JMP 0'
BITS = 4
ADDRESS = 3
ORDERS = 2**ADDRESS
# The bits of an order above the ones of the number.
WRITE_A, WRITE_B, JUMP = (1 << BITS + place for place in range(3))
NAMES = ('D0', 'D1', 'D2', 'D3', 'WA', 'WB', 'JMP')
HIGHEST_FIRST = tuple(reversed(range(BITS)))
STEP = 6
# The time for one order, in generations. The memory looks for it 12 times in it.
TICK = 12 * 16 * STEP
# How many periods after the start the first tick comes.
LATE = 7
# The lower bits of the address wait for the highest one.
WAITS = (112, 47)


def encode(line: str) -> int:
    """The word for an order."""
    found = re.fullmatch(r'\s*(?:(NOP)|(JMP)\s+0|MOV\s+(?:(B)\s*,\s*A|A\s*,\s*(\d+)))\s*', line, re.IGNORECASE)
    if not found:
        raise ValueError(f'there is MOV A,<number>, MOV B,A, JMP 0 and NOP, but no {line.strip() or "empty order"}')
    if found[4] is None:
        return JUMP if found[2] else WRITE_B if found[3] else 0
    number = int(found[4])
    if number >= 1 << BITS:
        raise ValueError(f'a register has room for 0 to {(1 << BITS) - 1}, not for {number}')
    return WRITE_A | number


def decode(word: int) -> str:
    """The order that a word means."""
    if word & WRITE_A:
        return f'MOV A,{word % WRITE_A}'
    return 'MOV B,A' if word & WRITE_B else 'JMP 0' if word & JUMP else 'NOP'


def program(text: str) -> list[int]:
    """The words of the memory. The places after the last order are 0."""
    words = [encode(line) for line in text.strip(' ;').split(';')]
    if len(words) > ORDERS:
        raise ValueError(f'there is room for {ORDERS} orders, not {len(words)}')
    return words + [0] * (ORDERS - len(words))


def processor(name: str, words: list[int]) -> Circuit:
    """The clock and the counter at the top, the memory below them, and the registers at the right."""
    circuit = Circuit(name, period=STEP)
    clock = circuit.add(Clock(TICK, first=LATE * STEP, pace=STEP), at=(114, -67), orientation='m90')
    counter = circuit.add(Counter(ADDRESS), at=(2, -87), orientation='m0')
    waits = [
        circuit.add(Delay(wait), at=at, orientation='r90')
        for wait, at in zip(WAITS, ((67, -35), (37, -25)), strict=True)
    ]
    memory = circuit.add(Rom(words, bits=len(NAMES)), at=(0, 0), orientation='m0')
    later = circuit.add(Shift(1, STEP), at=(148, 24), orientation='r180')
    jump = circuit.add(And, at=(129, 7), orientation='m90')
    a = circuit.add(Register(BITS), at=(96, 105))
    b = circuit.add(Register(BITS), at=(196, 53))

    lamps_p = [circuit.add(Lamp, at=(86 - 31 * bit, -21), orientation='m270') for bit in range(ADDRESS)]
    lamps_w = [circuit.add(Lamp(2), at=(2 + 24 * bit, 91), orientation='m270') for bit in range(len(NAMES))]
    lamps_a = {bit: circuit.add(Lamp(2), at=(176, 63 + 24 * row)) for row, bit in enumerate(HIGHEST_FIRST)}
    lamps_b = {bit: circuit.add(Lamp(2), at=(273, 53 + 24 * row)) for row, bit in enumerate(HIGHEST_FIRST)}
    ends = {bit: circuit.add_output(f'Q{bit}', at=(300, 54 + 24 * row)) for row, bit in enumerate(HIGHEST_FIRST)}
    write_a, write_b, back = lamps_w[BITS:]

    for bit in HIGHEST_FIRST:
        x, y = lamps_b[bit].at
        circuit.add_label(f'B{bit}', at=(x + 16, y + 12), of=lamps_b[bit])
        circuit.add_label(f'Q{bit}', at=(x + 19, y - 6), of=ends[bit])
    for text, part in (('CLOCK', clock), ('COUNTER', counter), ('ROM', memory), ('JUMP', jump), ('A', a), ('B', b)):
        circuit.add_label(text, part)
    for bit, lamp in enumerate(lamps_p):
        circuit.add_label(f'P{bit}', lamp)
    for bit, lamp in lamps_a.items():
        circuit.add_label(f'A{bit}', lamp)
    for text, lamp in zip(NAMES, lamps_w, strict=True):
        circuit.add_label(text, lamp)

    # The address of the next order.
    clock.Y >> counter.C
    for bit, lamp in enumerate(lamps_p):
        changed = counter.ports[f'Q{bit}']
        if bit < len(waits):
            changed >> waits[bit].A
            changed = waits[bit].Y
        changed >> lamp.A
        lamp.Y >> memory.ports[f'A{bit}']

    # The order, and the jump that it may be.
    for bit, lamp in enumerate(lamps_w):
        memory.ports[f'Q{bit}'] >> lamp.A
    back.Y >> later.A
    later.Y >> jump.A
    clock.Y >> jump.B
    jump.Y >> counter.R

    # The registers that it tells to write.
    for bit in range(BITS):
        lamps_w[bit].Y >> a.ports[f'D{bit}']
    write_a.Y >> a.W
    for bit, lamp in lamps_a.items():
        a.ports[f'Q{bit}'] >> lamp.A
    for bit, lamp in lamps_a.items():
        lamp.Y >> b.ports[f'D{bit}']
    write_b.Y >> b.W
    for bit, lamp in lamps_b.items():
        b.ports[f'Q{bit}'] >> lamp.A
    for bit, lamp in lamps_b.items():
        lamp.Y >> ends[bit]
    return circuit


def results(circuit: Circuit, orders: int = ORDERS) -> list[int]:
    """The number in B after each order, with the jumps as they come."""
    tick = TICK // STEP
    numbers = [0] * orders
    for bit in range(BITS):
        shown = circuit.simulate().word(f'Q{bit}', LATE + orders * tick, STEP)
        for order in range(orders):
            # An order is done when the next one begins. The delay of the output is not counted here.
            numbers[order] |= (shown >> (LATE + order * tick) & 1) << bit
    return numbers


circuit = processor('Program', program(PROGRAM))

if __name__ == '__main__':
    opts = GetOpt().option('program|p=s', default=PROGRAM).parse()
    if not opts or sys.argv[1:]:
        raise SystemExit(f"Usage: circuit.py [-p '<1 to {ORDERS} orders, as MOV A,5; MOV B,A; JMP 0>']")
    try:
        words = program(opts.program)
    except ValueError as error:
        raise SystemExit(f'circuit.py: {error}') from None

    circuit = processor('Program', words)
    address = 0
    for result in results(circuit):
        word = words[address]
        print(f'{address}  {word:0{len(NAMES)}b}  {decode(word):10}B = {result}')
        address = 0 if word & JUMP else (address + 1) % ORDERS
