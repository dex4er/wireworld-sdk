"""All the nine basic gates at work on the same two numbers. Each of them needs only one gate for numbers of any length.

    A  0 0 0 0 1 1 1 1  ---> +------+
                             | gate | ---> Y
    B  0 0 1 1 0 0 1 1  ---> +------+

    A            00001111     15
    B            00110011     51
    A and B      00000011      3    both
    A nand B     11111100    252    not both
    A or B       00111111     63    any of them
    A nor B      11000000    192    neither
    A xor B      00111100     60    only one
    A xnor B     11000011    195    both or neither
    A imply B    11110011    243    B, or not A
    A nimply B   00001100     12    A without B
    not A        11110000    240    the other one

A logic operation on two numbers looks at the bits in pairs: the lowest one of A with the lowest one of B, then the next ones, and no pair knows about the others. There is no carry as when numbers are added.
The two numbers here have each pair twice, 00, 01, 10 and 11, so the answer of each gate is its table of truth.

Programs use this to work with single bits of a number. "and" keeps the bits that are 1 in a mask and clears all the others, "or" sets bits, and "xor" turns them over. With "xor" twice you have the first
number back, and with a secret B this is a cipher. "xnor" is 1 where the numbers agree, and "nimply" takes away from A all that is in B.

How it is built in WireWorld:

- The chips of a computer have a gate for each bit, and all of them work at once. Here the bits come one after another, every 6 generations, so there is one gate, and it takes 8 times as long. It does not
  know how long the numbers are.

- The lowest bit goes first. On a wire that goes to the right it is the one furthest to the right, so a number stands on the wire as one writes it. The wires behind the gates are as long as a number.

- The numbers come from loops with 8 places, and go around for ever.

- The gates with a "not" in them send a signal when none comes, so they have a clock inside. It works all the time, and the bits have to come in time with it.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wireworld import Circuit, Entity
from wireworld.circuit import Part
from wireworld.library import And, BitSequence, Imply, Nand, Nimply, Nor, Not, Or, Xnor, Xor

GATES = {
    'and': And,
    'nand': Nand,
    'or': Or,
    'nor': Nor,
    'xor': Xor,
    'xnor': Xnor,
    'imply': Imply,
    'nimply': Nimply,
    'not': Not,
}
BITS = 8
STEP = 6
ROUND = BITS * STEP
A, B = 0b00001111, 0b00110011


def place(circuit: Circuit, operation: str, at: tuple[int, int]) -> Part:
    """The gate in its first shape for this distance of the signals. It is chosen now, as the wires have to be straight."""
    shapes = Entity(GATES[operation]).element.variants
    return circuit.add(
        GATES[operation], at=at, variant=next(number for number, shape in enumerate(shapes) if shape.takes(STEP))
    )


def gates(name: str, a: int, b: int) -> Circuit:
    """A row for each gate, with the loops of the numbers at the left and the answer on its way to the right."""
    circuit = Circuit(name, period=STEP)
    for number, (operation, kind) in enumerate(GATES.items()):
        y = 24 * number
        gate = place(circuit, operation, at=(36, y + 6))
        for port, value, down in (('A', a, 0), ('B', b, 12)):
            if port in gate.ports:
                loop = circuit.add(BitSequence(value, BITS, STEP), at=(0, y + down))

                loop.Q >> gate.ports[port]

                circuit.add_label(port, at=(-5, y + down + 2), of=loop)
        row = gate.Y.at[1]

        gate.Y >> circuit.add_output(kind.__name__, at=(104, row))

        circuit.add_label(operation.upper(), at=(56, row + 3), of=gate)
    return circuit


def answers(circuit: Circuit) -> dict[str, int]:
    """The number that comes out of each gate."""
    delay = circuit.element.variants[0].delay
    simulation = circuit.simulate()
    simulation.run(2 * ROUND + max(delay.values()))
    return {
        name: sum((ROUND + delay[name] + bit * STEP in times) << bit for bit in range(BITS))
        for name, times in ((name, set(simulation.history[name])) for name in delay)
    }


circuit = gates('Bitwise', A, B)

if __name__ == '__main__':
    opts = GetOpt().option('a=i', default=A).option('b=i', default=B).parse()
    if not opts or sys.argv[1:] or not 0 <= opts.a < 1 << BITS or not 0 <= opts.b < 1 << BITS:
        raise SystemExit(f'Usage: circuit.py [-a <0 to {(1 << BITS) - 1}>] [-b <0 to {(1 << BITS) - 1}>]')

    circuit = gates('Bitwise', opts.a, opts.b)
    for name, number in (('A', opts.a), ('B', opts.b), *answers(circuit).items()):
        print(f'{name:6}  {number:0{BITS}b}  {number:3}')
