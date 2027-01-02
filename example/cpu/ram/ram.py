"""A memory of four numbers. Each has an address, from 0 to 3, and can be written and read in any order.

                      W0 +--------+ Q0
              +---+ ---> | cell 0 | ---> +---+
              | d |   W1 +--------+ Q1   | m |
    W ------> | e | ---> | cell 1 | ---> | u |
              | c |   W2 +--------+ Q2   | l | ------> Q
              | o | ---> | cell 2 | ---> | t |
              | d |   W3 +--------+ Q3   | i |
              | e | ---> | cell 3 | ---> | p |
              | r |      +--------+      | l |
              +---+          ^           | e |
                ^            |           | x |
                |            D           | e |
                |                        | r |
                |                        +---+
                |                          ^
    A1, A0 -----+--------> wait -----------+

    W  A1 A0    what happens
    0  a        the number of the cell a comes out on Q, and stays in the cell
    1  a        the number on D goes into the cell a, and the one from before comes out on Q

This is a RAM. The name stands for "random access memory": any cell can be the next one, and it takes the same time for each of them. A tape has to be wound first.
The address is what makes it possible. It is a number itself, so a program can calculate it, and this is how a computer goes through a list or finds a letter in a text.

Around the cells there are two parts, which are each other in a mirror:

- The decoder is for writing. D goes to all the cells at once, but only one of them gets the order W to take it.
- The multiplexer is for reading. All the cells show their numbers all the time, and only one of them gets through.

Two more addresses need only one more bit, so 32 bits are enough for 4 billion cells. Large memories have their cells in a square, with a decoder for the rows and another one for the columns.

How it is built in WireWorld:

- A cell is a loop of wire with 4 places, and an electron in a place is a 1. So a number is not in 4 flip-flops side by side, but goes around, and comes and goes bit by bit, from the
  lowest one on. W and the address have to stay for all the 4 bits. Longer numbers need only longer loops: the decoder and the multiplexer stay as they are.

- Nobody has to know where in the loop a number begins. When a number is written at some moment and read a multiple of 4 signals later, the loop is just where it was. So all the
  orders begin at multiples of 4 signals.

- A multiplexer with four inputs may be a tree of three small ones, but then A0 has to come to two of them. Here they are in a row, as in the decoder. The first one has the cells 0 and 1, and A0 chooses.
  At the second one the cell 2 gets on when the address is 2, and at the third one the cell 3 when it is 3. A Demultiplexer asks these two questions about the address. Nothing crosses there.

- D has to come to all the cells, and it crosses three of the four wires of the decoder. The fourth Cross is at the left, where the address goes both to the decoder and to the
  multiplexer.

- An order needs time to get through the decoder and to the cells, and the number of a cell comes out in time with it. The address for the multiplexer would be there much too
  early, so it waits in two delay lines.
"""

from wirematrix import Circuit
from wirematrix.library import Cross, Decoder, Delay, Demultiplexer, Memory, Multiplexer

STEP = 6
CELLS = 4
BITS = 4
# How long the address waits for the cells, in generations.
WAIT = 94


def ram(name: str) -> Circuit:
    """The cells between the decoder and the multiplexers. There is a 0 in each of them at the start."""
    circuit = Circuit(name, period=STEP)
    a1 = circuit.add_input('A1', at=(0, 4))
    a0 = circuit.add_input('A0', at=(0, 14))
    write = circuit.add_input('W', at=(0, 23))
    data = circuit.add_input('D', at=(0, 77))

    # Who gets the order to write.
    cross = circuit.add(Cross, at=(4, 4))
    decoder = circuit.add(Decoder, at=(19, 8), orientation='m180')

    a1 >> cross.A
    a0 >> cross.B
    cross.Y >> decoder.A1
    cross.Z >> decoder.A0
    write >> decoder.E

    # The data comes from below, and goes over the wire of each order to the next cell.
    cells = [
        circuit.add(Memory(0, BITS, STEP, write=True), at=(80, 13 + 20 * number), orientation='m180')
        for number in range(CELLS)
    ]
    for number in range(CELLS - 1, 0, -1):
        over = circuit.add(Cross, at=(58, 14 + 19 * number), orientation='m180')

        data >> cells[number].D
        data >> over.A
        decoder.ports[f'Y{number}'] >> over.B
        over.Z >> cells[number].W
        data = over.Y
    data >> cells[0].D
    decoder.Y0 >> cells[0].W

    # Who is read, a while later.
    late_a1 = circuit.add(Delay(WAIT), at=(50, -16))
    late_a0 = circuit.add(Delay(WAIT), at=(62, -1))
    place = circuit.add(Demultiplexer, at=(105, 3), orientation='m180')
    low = circuit.add(Multiplexer, at=(101, 17))
    two = circuit.add(Multiplexer, at=(117, 22))
    three = circuit.add(Multiplexer, at=(130, 37))

    cells[0].Q >> low.A
    cells[1].Q >> low.B
    a1 >> late_a1.A
    cross.Z >> late_a0.A
    late_a1.Y >> place.A
    late_a0.Y >> place.S
    late_a0.Y >> low.S
    low.Y >> two.A
    cells[2].Q >> two.B
    place.Y >> two.S
    two.Y >> three.A
    cells[3].Q >> three.B
    place.Z >> three.S
    three.Y >> circuit.add_output('Q', at=(146, 44))

    for number, cell in enumerate(cells):
        circuit.add_label(str(number), cell)
    return circuit


circuit = ram('Cells')
