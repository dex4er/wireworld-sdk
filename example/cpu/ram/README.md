# RAM

A memory of four numbers, each with an address.

![Orders go from four tapes into the memory, and the numbers go around in its cells](ram.gif)

A computer has to put numbers aside and to find them again. In a random access memory each number has a cell, and each cell has an address, which is a number itself. Any cell can be
the next one, and all of them answer equally fast. On a tape you would have to wind first.

| `W` | `A1` | `A0` | What happens                                                     |
| --- | ---- | ---- | ---------------------------------------------------------------- |
| 0   | 0    | 1    | The number of the cell 1 comes out on `Q`, and stays in the cell |
| 1   | 0    | 1    | The number on `D` goes into the cell 1, and the old one to `Q`   |

It has three parts:

- The **decoder** turns the address into a place. It gives the order `W` to a single cell, so only this one takes the number, although `D` comes to all of them.
- The **cells** are loops of wire with 4 places each. An electron is a 1, so you can read the numbers in the picture.
- The **multiplexers** do the opposite of the decoder. All the cells show their numbers all the time, and the address chooses the one that gets through.

The numbers come and go bit by bit, from the lowest one on. So an order takes 4 signals, or 24 generations, and the answer to it comes 247 generations later. In the meantime the next orders are
on their way already, as on an assembly line.

## Four tapes

`circuit.py` gives the memory its orders from four tapes, which go around:

| Order | 1     | 2     | 3      | 4     | 5   | 6   | 7   | 8   |
| ----- | ----- | ----- | ------ | ----- | --- | --- | --- | --- |
|       | `0=5` | `1=9` | `2=12` | `3=3` | `3` | `1` | `0` | `2` |
| `A1`  | 0     | 0     | 1      | 1     | 1   | 0   | 0   | 1   |
| `A0`  | 0     | 1     | 0      | 1     | 1   | 1   | 0   | 0   |
| `W`   | 1     | 1     | 1      | 1     | 0   | 0   | 0   | 0   |
| `D`   | 5     | 9     | 12     | 3     | 0   | 0   | 0   | 0   |

First it writes four numbers, and then it reads them in another order. This is a processor in its simplest form: a list of orders, one after another. It has no way to do something else when a
number is not the one that it wants, so it is not a computer yet.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Ram"
---
flowchart LR
    subgraph Cells["Cells"]
        Decoder("Decoder [X/Y]")
        Memory("Memory (0)")
        Memory_2("Memory (1)")
        Memory_3("Memory (2)")
        Memory_4("Memory (3)")
        Delay@{ shape: delay, label: "Delay" }
        Delay_2@{ shape: delay, label: "Delay" }
        Demultiplexer("Demultiplexer [DMUX]")
        Multiplexer("Multiplexer [MUX]")
        Multiplexer_2("Multiplexer [MUX]")
        Multiplexer_3("Multiplexer [MUX]")
    end
    BitSequence@{ shape: lean-r, label: "A1" }
    BitSequence_2@{ shape: lean-r, label: "A0" }
    BitSequence_3@{ shape: lean-r, label: "W" }
    BitSequence_4@{ shape: lean-r, label: "D" }
    Lamp@{ shape: circle, label: "WRITE" }
    Lamp_2@{ shape: circle, label: "READ" }
    Q(["Q"])
    Lamp_2 e1@--> Q
    BitSequence_2 e2@-->|"A0"| Decoder
    BitSequence e3@-->|"A1"| Decoder
    Lamp e4@-->|"E"| Decoder
    BitSequence_4 e5@-->|"D"| Memory
    Decoder e6@-->|"Y0 → W"| Memory
    BitSequence_4 e7@-->|"D"| Memory_2
    Decoder e8@-->|"Y1 → W"| Memory_2
    BitSequence_4 e9@-->|"D"| Memory_3
    Decoder e10@-->|"Y2 → W"| Memory_3
    BitSequence_4 e11@-->|"D"| Memory_4
    Decoder e12@-->|"Y3 → W"| Memory_4
    BitSequence e13@--> Delay
    BitSequence_2 e14@--> Delay_2
    Delay e15@-->|"A"| Demultiplexer
    Delay_2 e16@-->|"S"| Demultiplexer
    Memory e17@-->|"A"| Multiplexer
    Memory_2 e18@-->|"B"| Multiplexer
    Delay_2 e19@-->|"S"| Multiplexer
    Multiplexer e20@-->|"A"| Multiplexer_2
    Memory_3 e21@-->|"B"| Multiplexer_2
    Demultiplexer e22@-->|"Y → S"| Multiplexer_2
    Multiplexer_2 e23@-->|"A"| Multiplexer_3
    Memory_4 e24@-->|"B"| Multiplexer_3
    Demultiplexer e25@-->|"Z → S"| Multiplexer_3
    BitSequence_3 e26@--> Lamp
    Multiplexer_3 e27@--> Lamp_2
    e1@{ step: 8 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    e4@{ step: 2 }
    e5@{ step: 1 }
    e6@{ step: 3 }
    e7@{ step: 1 }
    e8@{ step: 3 }
    e9@{ step: 1 }
    e10@{ step: 3 }
    e11@{ step: 1 }
    e12@{ step: 3 }
    e13@{ step: 1 }
    e14@{ step: 1 }
    e15@{ step: 2 }
    e16@{ step: 2 }
    e17@{ step: 4 }
    e18@{ step: 4 }
    e19@{ step: 2 }
    e20@{ step: 5 }
    e21@{ step: 4 }
    e22@{ step: 3 }
    e23@{ step: 6 }
    e24@{ step: 4 }
    e25@{ step: 3 }
    e26@{ step: 1 }
    e27@{ step: 7 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2 lamp
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2,BitSequence_3,BitSequence_4 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Q pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Ram in their places, with the wires between them](Ram.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py -p 0=1,0,0=7,0
```

`-p` is another list, with at most 8 orders. The last one is repeated until the tapes are full. The script prints what comes out of the memory:

```text
cell 0 gets 5
cell 1 gets 9
cell 2 gets 12
cell 3 gets 3
cell 3 has 3
cell 1 has 9
cell 0 has 5
cell 2 has 12
```

## The memory live

`store.py` is the same memory, and you give the orders. `2=13` puts 13 into the cell 2, and `2` asks for its number. There is an answer to each line. When a number is written, it is the old one,
which is just on its way out:

```console
$ uv run store.py --engine golly
2=13
0
2
13
2=7
13
2
7
```

The cells are 0 to 3, and the numbers 0 to 15. All of them are 0 at the start.

`--engine golly` shows it in the window of Golly. There you can see an order go through the decoder to a single cell, and the number in its loop change. `model`, the default, is a simulation without
WireWorld, and `wireworld` and `bgolly` are the cells without a window.

## No tree, but a train

Both the decoder and the multiplexers could be trees: one bit of the address chooses a half, and the next bit one of the two cells in it. But then the wire of `A0` has to come to two places, and
crosses another one. Here they are lines with stops. In the decoder the order `W` goes along the line, and gets off at 3, at 2 or at 1, or stays until the end:

```text
A1, A0 --> [ is it 3? is it 2? ]
                 |        |      A0
                 v        v      v
W ------------> 3? ----> 2? --> 1? ----> cell 0
                 |        |      |
                 v        v      v
              cell 3   cell 2  cell 1
```

At the other side the numbers get on in the same way, and only the one with the right address does. So neither of them has crossing wires.

There are only four crossings in the whole memory. `D` has to come to all the cells, and goes over three wires of the decoder. The fourth one is at the left, where the address goes to both sides.

The comments in the scripts explain how it is built, and the ones of `Decoder` in the library how the line works.
