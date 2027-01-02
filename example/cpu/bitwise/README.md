# Bitwise

`and`, `or`, `xor` and the others for whole numbers, as a filter for the shell. Behind it is a single gate.

```console
$ echo '12 10' | uv run bitwise.py and
8
```

![Two numbers come to each of the nine gates bit by bit, and the answers go away on long wires](bitwise.gif)

The picture has all the nine gates, and each of them gets the same two numbers, 15 and 51. A logic operation looks at their bits in pairs. No pair knows about the others, so one gate is enough for
numbers of any length, when the bits come one after another:

| `A`      | 0   | 0   | 0   | 0   | 1   | 1   | 1   | 1   | 15  |                          |
| -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ------------------------ |
| `B`      | 0   | 0   | 1   | 1   | 0   | 0   | 1   | 1   | 51  |                          |
| `and`    | 0   | 0   | 0   | 0   | 0   | 0   | 1   | 1   | 3   | both                     |
| `nand`   | 1   | 1   | 1   | 1   | 1   | 1   | 0   | 0   | 252 | not both                 |
| `or`     | 0   | 0   | 1   | 1   | 1   | 1   | 1   | 1   | 63  | any of them              |
| `nor`    | 1   | 1   | 0   | 0   | 0   | 0   | 0   | 0   | 192 | neither                  |
| `xor`    | 0   | 0   | 1   | 1   | 1   | 1   | 0   | 0   | 60  | only one, so they differ |
| `xnor`   | 1   | 1   | 0   | 0   | 0   | 0   | 1   | 1   | 195 | both or neither          |
| `imply`  | 1   | 1   | 1   | 1   | 0   | 0   | 1   | 1   | 243 | if `A`, then `B`         |
| `nimply` | 0   | 0   | 0   | 0   | 1   | 1   | 0   | 0   | 12  | `A` without `B`          |
| `not`    | 1   | 1   | 1   | 1   | 0   | 0   | 0   | 0   | 240 | `A` turned over          |

The two numbers have each pair of bits twice, so a row is the table of truth of its gate. How each gate works inside is in [the list of the basic gates](../../../docs/gates).

The lowest bit goes first. On the way to the right it is the one furthest to the right, so a number stands on its wire as you would write it.

## The filter

The operation is the argument, and the numbers, from 0 to 255, come from the standard input. There is an answer to each line. It is written as the first number of the line, decimal, hexadecimal or binary:

```console
$ printf '202 15\n0xca 0x0f\n0b11001010 15\n' | uv run bitwise.py and
10
0x0a
0b00001010
```

`not` takes one number. So it can stand behind another operation, and then both together are a gate again:

```console
$ echo '12 10' | uv run bitwise.py and | uv run bitwise.py not
247
$ echo '12 10' | uv run bitwise.py nand
247
```

What these operations are good for:

- `and` with a mask keeps some bits and clears the others: `202 15` gives the lower half of 202.
- `or` sets bits, and `nimply` clears the ones that are in the second number.
- `xor` turns bits over, and the same once more turns them back. With a secret second number this is a simple cipher.
- `xnor` is 1 where both numbers agree.

`--engine golly` shows the gate in the window of Golly, where you can see both numbers on their way until they meet. `--engine model`, the default, is a simulation without WireWorld, and `wireworld` and
`bgolly` are the cells without a window.

```bash
echo '0b1100 0b1010' | uv run bitwise.py --engine golly --speed 3 xor
```

## All the gates

`circuit.py` is the circuit of the picture. The numbers go around in loops of wire, a loop for each input:

```mermaid
---
title: "Bitwise"
---
flowchart LR
    And("And [#amp;]")
    BitSequence@{ shape: lean-r, label: "A" }
    BitSequence_2@{ shape: lean-r, label: "B" }
    Nand("Nand [#amp;#92;]")
    BitSequence_3@{ shape: lean-r, label: "A" }
    BitSequence_4@{ shape: lean-r, label: "B" }
    Or("Or [≥1]")
    BitSequence_5@{ shape: lean-r, label: "A" }
    BitSequence_6@{ shape: lean-r, label: "B" }
    Nor("Nor [≥1#92;]")
    BitSequence_7@{ shape: lean-r, label: "A" }
    BitSequence_8@{ shape: lean-r, label: "B" }
    Xor("Xor [=1]")
    BitSequence_9@{ shape: lean-r, label: "A" }
    BitSequence_10@{ shape: lean-r, label: "B" }
    Xnor("Xnor [=1#92;]")
    BitSequence_11@{ shape: lean-r, label: "A" }
    BitSequence_12@{ shape: lean-r, label: "B" }
    Imply("Imply")
    BitSequence_13@{ shape: lean-r, label: "A" }
    BitSequence_14@{ shape: lean-r, label: "B" }
    Nimply("Nimply")
    BitSequence_15@{ shape: lean-r, label: "A" }
    BitSequence_16@{ shape: lean-r, label: "B" }
    Not("Not [1#92;]")
    BitSequence_17@{ shape: lean-r, label: "A" }
    And_2(["And"])
    Nand_2(["Nand"])
    Or_2(["Or"])
    Nor_2(["Nor"])
    Xor_2(["Xor"])
    Xnor_2(["Xnor"])
    Imply_2(["Imply"])
    Nimply_2(["Nimply"])
    Not_2(["Not"])
    And e1@--> And_2
    Nand e2@--> Nand_2
    Or e3@--> Or_2
    Nor e4@--> Nor_2
    Xor e5@--> Xor_2
    Xnor e6@--> Xnor_2
    Imply e7@--> Imply_2
    Nimply e8@--> Nimply_2
    Not e9@--> Not_2
    BitSequence e10@-->|"A"| And
    BitSequence_2 e11@-->|"B"| And
    BitSequence_3 e12@-->|"A"| Nand
    BitSequence_4 e13@-->|"B"| Nand
    BitSequence_5 e14@-->|"A"| Or
    BitSequence_6 e15@-->|"B"| Or
    BitSequence_7 e16@-->|"A"| Nor
    BitSequence_8 e17@-->|"B"| Nor
    BitSequence_9 e18@-->|"A"| Xor
    BitSequence_10 e19@-->|"B"| Xor
    BitSequence_11 e20@-->|"A"| Xnor
    BitSequence_12 e21@-->|"B"| Xnor
    BitSequence_13 e22@-->|"A"| Imply
    BitSequence_14 e23@-->|"B"| Imply
    BitSequence_15 e24@-->|"A"| Nimply
    BitSequence_16 e25@-->|"B"| Nimply
    BitSequence_17 e26@--> Not
    e1@{ step: 2 }
    e2@{ step: 2 }
    e3@{ step: 2 }
    e4@{ step: 2 }
    e5@{ step: 2 }
    e6@{ step: 2 }
    e7@{ step: 2 }
    e8@{ step: 2 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 1 }
    e13@{ step: 1 }
    e14@{ step: 1 }
    e15@{ step: 1 }
    e16@{ step: 1 }
    e17@{ step: 1 }
    e18@{ step: 1 }
    e19@{ step: 1 }
    e20@{ step: 1 }
    e21@{ step: 1 }
    e22@{ step: 1 }
    e23@{ step: 1 }
    e24@{ step: 1 }
    e25@{ step: 1 }
    e26@{ step: 1 }
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2,BitSequence_3,BitSequence_4,BitSequence_5,BitSequence_6,BitSequence_7,BitSequence_8,BitSequence_9,BitSequence_10,BitSequence_11,BitSequence_12,BitSequence_13,BitSequence_14,BitSequence_15,BitSequence_16,BitSequence_17 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class And_2,Nand_2,Or_2,Nor_2,Xor_2,Xnor_2,Imply_2,Nimply_2,Not_2 pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Bitwise in their places, with the wires between them](Bitwise.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py -a 202 -b 15
```

`-a` and `-b` are other numbers. The script prints the answers of all the gates:

```text
A       00001111   15
B       00110011   51
And     00000011    3
Nand    11111100  252
Or      00111111   63
Nor     11000000  192
Xor     00111100   60
Xnor    11000011  195
Imply   11110011  243
Nimply  00001100   12
Not     11110000  240
```

The chips of a computer have a gate for each bit, and all of them work at once. This is faster and takes more room. Some of the first computers worked bit by bit, as it is done here.
