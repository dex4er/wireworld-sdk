# Inception

WireWorld in WireWorld: each cell of a small WireWorld is a circuit in a larger one, with its own gates, wires and electrons.

![An electron of the small WireWorld goes around in a loop of four cells, and the lamp of each one lights up in turn](loop.gif)

There are four steps, each in a script of its own:

| Script                     | The WireWorld inside                                                              |
| -------------------------- | --------------------------------------------------------------------------------- |
| [row.py](row.py)           | a wire of five cells, with an electron that runs to its end                       |
| [loop.py](loop.py)         | a loop of four cells, a clock: its electron never gets lost                       |
| [junction.py](junction.py) | three wires that meet: one electron goes on as two, two as one, and three as none |
| [inverter.py](inverter.py) | a whole gate, the `Not`, with a clock inside and an input                         |

## A cell

A cell of a wire becomes a head when there is one at its left or at its right, but not when it is a head or a tail itself. So two `Or`
gates and "A and not B" are the whole rule, and [cell.py](cell.py) tells how they work together. There is no clock and no flip-flop:

| In a chip                               | Here                                             |
| --------------------------------------- | ------------------------------------------------ |
| two flip-flops that keep the head, tail | a signal that is on its way back to the gate     |
| a clock for all the cells               | ways of the same length, 78 generations for each |

A cell [in silicon](../../../docs/silicon/README.md) has the same gates, and both of these flip-flops.

One cell inside takes about 300 cells outside, and one generation 78 of them. In the gate, where the cells have more neighbours, these are about 460 and 102.

## A row

![An electron of the small WireWorld runs along five cells from the left to the right](row.gif)

```bash
uv run row.py
uv run row.py --heads 1,5
uv run wirematrix open row.py
```

The script prints the heads in each generation, first the ones of the lamps, and then the ones of a real wire with five cells. Both
have to be the same. These are two electrons that meet:

```text
            inside     a wire
   0    0   # . . . #   # . . . #
  78    1   . # . # .   . # . # .
 156    2   . . # . .   . . # . .
 234    3   . . . . .   . . . . .
 312    4   . . . . .   . . . . .
 390    5   . . . . .   . . . . .
```

This is what it is made of:

```mermaid
---
title: "Row"
---
flowchart LR
    Or("Or [≥1]")
    Nimply("Nimply")
    Shift("Shift")
    Shift_2("Shift")
    Shift_3("Shift")
    Or_2("Or [≥1]")
    Lamp@{ shape: circle, label: "1" }
    Or_3("Or [≥1]")
    Nimply_2("Nimply")
    Shift_4("Shift")
    Shift_5("Shift")
    Shift_6("Shift")
    Or_4("Or [≥1]")
    Lamp_2@{ shape: circle, label: "2" }
    Or_5("Or [≥1]")
    Nimply_3("Nimply")
    Shift_7("Shift")
    Shift_8("Shift")
    Shift_9("Shift")
    Or_6("Or [≥1]")
    Lamp_3@{ shape: circle, label: "3" }
    Or_7("Or [≥1]")
    Nimply_4("Nimply")
    Shift_10("Shift")
    Shift_11("Shift")
    Shift_12("Shift")
    Or_8("Or [≥1]")
    Lamp_4@{ shape: circle, label: "4" }
    Or_9("Or [≥1]")
    Nimply_5("Nimply")
    Shift_13("Shift")
    Shift_14("Shift")
    Shift_15("Shift")
    Or_10("Or [≥1]")
    Lamp_5@{ shape: circle, label: "5" }
    Shift_4 e1@-->|"A"| Or
    Or e2@-->|"A"| Nimply
    Or_2 e3@-->|"B"| Nimply
    Nimply e4@--> Shift
    Shift e5@--> Shift_2
    Shift_2 e6@--> Shift_3
    Shift_2 e7@-->|"A"| Or_2
    Shift_3 e8@-->|"B"| Or_2
    Shift e9@--> Lamp
    Shift_7 e10@-->|"A"| Or_3
    Shift e11@-->|"B"| Or_3
    Or_3 e12@-->|"A"| Nimply_2
    Or_4 e13@-->|"B"| Nimply_2
    Nimply_2 e14@--> Shift_4
    Shift_4 e15@--> Shift_5
    Shift_5 e16@--> Shift_6
    Shift_5 e17@-->|"A"| Or_4
    Shift_6 e18@-->|"B"| Or_4
    Shift_4 e19@--> Lamp_2
    Shift_10 e20@-->|"A"| Or_5
    Shift_4 e21@-->|"B"| Or_5
    Or_5 e22@-->|"A"| Nimply_3
    Or_6 e23@-->|"B"| Nimply_3
    Nimply_3 e24@--> Shift_7
    Shift_7 e25@--> Shift_8
    Shift_8 e26@--> Shift_9
    Shift_8 e27@-->|"A"| Or_6
    Shift_9 e28@-->|"B"| Or_6
    Shift_7 e29@--> Lamp_3
    Shift_13 e30@-->|"A"| Or_7
    Shift_7 e31@-->|"B"| Or_7
    Or_7 e32@-->|"A"| Nimply_4
    Or_8 e33@-->|"B"| Nimply_4
    Nimply_4 e34@--> Shift_10
    Shift_10 e35@--> Shift_11
    Shift_11 e36@--> Shift_12
    Shift_11 e37@-->|"A"| Or_8
    Shift_12 e38@-->|"B"| Or_8
    Shift_10 e39@--> Lamp_4
    Shift_10 e40@-->|"B"| Or_9
    Or_9 e41@-->|"A"| Nimply_5
    Or_10 e42@-->|"B"| Nimply_5
    Nimply_5 e43@--> Shift_13
    Shift_13 e44@--> Shift_14
    Shift_14 e45@--> Shift_15
    Shift_14 e46@-->|"A"| Or_10
    Shift_15 e47@-->|"B"| Or_10
    Shift_13 e48@--> Lamp_5
    e1@{ step: 1 }
    e2@{ step: 2 }
    e3@{ step: 7 }
    e4@{ step: 3 }
    e5@{ step: 4 }
    e6@{ step: 5 }
    e7@{ step: 5 }
    e8@{ step: 6 }
    e9@{ step: 4 }
    e10@{ step: 4 }
    e11@{ step: 4 }
    e12@{ step: 5 }
    e13@{ step: 4 }
    e14@{ step: 6 }
    e15@{ step: 1 }
    e16@{ step: 2 }
    e17@{ step: 2 }
    e18@{ step: 3 }
    e19@{ step: 1 }
    e20@{ step: 7 }
    e21@{ step: 1 }
    e22@{ step: 2 }
    e23@{ step: 7 }
    e24@{ step: 3 }
    e25@{ step: 4 }
    e26@{ step: 5 }
    e27@{ step: 5 }
    e28@{ step: 6 }
    e29@{ step: 4 }
    e30@{ step: 10 }
    e31@{ step: 4 }
    e32@{ step: 5 }
    e33@{ step: 10 }
    e34@{ step: 6 }
    e35@{ step: 7 }
    e36@{ step: 8 }
    e37@{ step: 8 }
    e38@{ step: 9 }
    e39@{ step: 7 }
    e40@{ step: 7 }
    e41@{ step: 8 }
    e42@{ step: 13 }
    e43@{ step: 9 }
    e44@{ step: 10 }
    e45@{ step: 11 }
    e46@{ step: 11 }
    e47@{ step: 12 }
    e48@{ step: 10 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5 lamp
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Row in their places, with the wires between them](Row.svg)

## A loop

```bash
uv run loop.py
uv run wirematrix open loop.py
```

It is the smallest clock of WireWorld, with four generations for a round, and so 312 outside. The ways between its cells are not equally
long, and it works all the same. The comments in the script tell why.

Each cell is made of the same gates as in the row, and only the places are others:

![The parts of Loop in their places, with the wires between them](Loop.svg)

## A junction

![An electron of the small WireWorld comes to the cell in the middle and goes on in both of the other wires](junction.gif)

```bash
uv run junction.py
uv run junction.py --heads 1,2
uv run junction.py --heads 1,2,3
uv run wirematrix open junction.py
```

The cell 4 has three neighbours, so for the first time it matters that "one or two heads" light a cell and three do not. Two
electrons that come together leave as one, in the wire where none came from:

```text
            inside   a wire
   0    0   # # . .   # # . .
  78    1   . . . #   . . . #
 156    2   . . # .   . . # .
 234    3   . . . .   . . . .
```

Three stop each other, and nothing is left:

```text
            inside   a wire
   0    0   # # # .   # # # .
  78    1   . . . .   . . . .
 156    2   . . . .   . . . .
 234    3   . . . .   . . . .
```

Counting to three is easier than it looks. "One or two of three" means that they are not all the same, and this is the gate `NotAllEqual`. It
compares the one in the middle with both of the others:

```text
Y = (A xor B) or (B xor C)
```

And there is one more new thing: with three neighbours the wires get in the way of each other, so this is the first step with a
`Cross`.

![The parts of Junction in their places, with the wires between them](Junction.svg)

## A gate

![The gate Not, a pattern of 17 cells: a ring with an electron at the top, and below it two arms that meet between the input and the output](not.gif)
![The same shape made of circuits, with a lamp in each one. They light up in turn, as the cells of the small pattern become heads](inverter.gif)

These are the same gate. At the left is the pattern in WireWorld, and at the right each of its cells is a circuit. Both animations take a generation inside for the
same time, so a lamp at the right flashes when its cell at the left is a head. First there is a signal on `A`, and `Y` stays silent. In the next round
there is none, and an electron comes out at `Y`.

```bash
uv run inverter.py
uv run inverter.py --bits 01
uv run wirematrix open inverter.py
```

This is the third shape of `Not` in the library. At the left is the pattern, and at the right are the names of its cells:

```text
. . . # .          1
. . # . #        6   2
. . # . ~        5   3
. # . @ .      11  4
# . . . #    12      7
# . # . #    13  10  8
. # . # .      14   9
A . # . Y    A   10  Y
```

- **The clock.** The electron at the top goes around in 6 generations. Each time it sends one down on both sides.
- **A is 0.** The right way is shorter, so this electron is the first one at the bottom. It goes out through `Y`. On its way it lights both cells 10, and with the
  electron from the left these are three heads around 14. So that one ends there.
- **A is 1.** Now the electron from `A` is the first one. It lights both cells 10 from the other side, and the three heads are around 9. Nothing comes
  out at `Y`.

`--bits` is what comes to `A`, in turns of the clock. With `10` there is an electron in the generation 6, and none in 12. So `Y` is silent in the generation 10, and
answers in 16. The columns are the cells from 1 to 14, `A` and `Y`:

```text
            inside                           a wire
   0    0   . . . # . . . . . . . . . . . .   . . . # . . . . . . . . . . . .
 102    1   . . . . # . # . . . . . . . . .   . . . . # . # . . . . . . . . .
 204    2   . . . . . # . # . . # . . . . .   . . . . . # . # . . # . . . . .
 306    3   # . . . . . . . # . . # . . . .   # . . . . . . . # . . # . . . .
 408    4   . # . . . . . . . # . . # . . #   . # . . . . . . . # . . # . . #
 510    5   . . # . . . . . . . . . . . . .   . . # . . . . . . . . . . . . .
 612    6   . . . # . . . . . . . . . . # .   . . . # . . . . . . . . . . # .
 714    7   . . . . # . # . . . . . . # . .   . . . . # . # . . . . . . # . .
 816    8   . . . . . # . # . # # . # . . .   . . . . . # . # . # # . # . . .
 918    9   # . . . . . . . . . . # . . . .   # . . . . . . . . . . # . . . .
1020   10   . # . . . . . . . . . . . . . .   . # . . . . . . . . . . . . . .
1122   11   . . # . . . . . . . . . . . . .   . . # . . . . . . . . . . . . .
1224   12   . . . # . . . . . . . . . . . .   . . . # . . . . . . . . . . . .
1326   13   . . . . # . # . . . . . . . . .   . . . . # . # . . . . . . . . .
1428   14   . . . . . # . # . . # . . . . .   . . . . . # . # . . # . . . . .
1530   15   # . . . . . . . # . . # . . . .   # . . . . . . . # . . # . . . .
1632   16   . # . . . . . . . # . . # . . #   . # . . . . . . . # . . # . . #
1734   17   . . # . . . . . . . . . . . . .   . . # . . . . . . . . . . . . .
1836   18   . . . # . . . . . . . . . . # .   . . . # . . . . . . . . . . # .
1938   19   . . . . # . # . . . . . . # . .   . . . . # . # . . . . . . # . .
2040   20   . . . . . # . # . # # . # . . .   . . . . . # . # . # # . # . . .
2142   21   # . . . . . . . . . . # . . . .   # . . . . . . . . . . # . . . .
2244   22   . # . . . . . . . . . . . . . .   . # . . . . . . . . . . . . . .
```

Both cells 10 have the same neighbours, so they always do the same. Here they are one circuit, and its head counts twice. That leaves 16
circuits, which [tiles.py](tiles.py) has ready in three kinds:

| Kind     | Neighbours       | When heads light it          |
| -------- | ---------------- | ---------------------------- |
| plain    | two              | `A or B`                     |
| junction | three            | `NotAllEqual`                |
| twins    | two and the pair | `(A or B) xor` both cells 10 |

They are put together as the blocks of a chip. Only the distances differ, and a `Shift` on each wire makes up for them, so that every piece of news is there
in time.

Each frame is a cell, and the boxes between them are these `Shift`:

![The parts of Inverter in their places, with the wires between them](Inverter.svg)
