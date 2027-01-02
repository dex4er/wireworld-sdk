# Arithmetic

Numbers are added and subtracted bit by bit, by a filter for the shell.

```console
$ echo '13 6' | uv run arithmetic.py add
19
$ echo '6 13' | uv run arithmetic.py sub
-7
```

![Two numbers go through an adder, and through a subtractor in both orders](arithmetic.gif)

In the picture 13 and 6 are added, then 6 is subtracted from 13, and at the bottom 13 from 6. The bits come from the loops at the left, the lowest one first, and the answers stand on the wires at the right as
you would write them.

An adder and a subtractor are almost the same thing. In both a bit of the answer is 1 when an odd number of three bits is 1: the one of `A`, the one of `B`, and the one that is left from the place before. They differ only in what
they leave for the next place:

| `A` | `B` | The adder carries | The subtractor borrows |
| --- | --- | ----------------- | ---------------------- |
| 0   | 0   | nothing           | as before              |
| 0   | 1   | as before         | 1                      |
| 1   | 0   | as before         | nothing                |
| 1   | 1   | 1                 | as before              |

So each pair of bits either decides by itself or changes nothing, and a flip-flop is enough to remember it. The subtractor is the smaller one of the two, as it does not need a `Not`.

## Below zero

A number has 8 bits here, and a place more. The adder needs it for the last carry. For the subtractor `A` has a 1 there, as if somebody lent it 256:

```text
A      1 00001101   256 + 13        A      1 00000110   256 + 6
B      0 00000110         6         B      0 00001101        13
D      1 00000111   256 + 7         D      0 11111001   256 - 7
```

When the 1 comes out again, nobody needed the loan, and the rest is the answer. When it is gone, the answer is below zero. Computers leave the first place out and keep only `11111001` for -7. This is
[two's complement](https://en.wikipedia.org/wiki/Two%27s_complement), and the first place is the carry flag of many processors.

It does one thing more: it pays all debts, so the next numbers can follow at once.

## The filter

The operation is the argument, and the numbers, two in each line and from 0 to 255, come from the standard input. There is an answer to each line. It is written as the first number of the line, decimal, hexadecimal or
binary:

```console
$ printf '200 100\n0xff 0x01\n0b1000 1\n' | uv run arithmetic.py add
300
0x100
0b1001
```

For `and`, `xor` and the others there is such a filter in [bitwise](../bitwise).

`--engine golly` shows it in the window of Golly, where you can see both numbers on their way until they meet. `--engine model`, the default, is a simulation without WireWorld, and `wireworld` and `bgolly` are the
cells without a window.

```bash
echo '6 13' | uv run arithmetic.py --engine golly --speed 3 sub
```

## All three together

`circuit.py` is the circuit of the picture:

```mermaid
---
title: "Arithmetic"
---
flowchart LR
    BitSequence@{ shape: lean-r, label: "A" }
    BitSequence_2@{ shape: lean-r, label: "B" }
    SerialAdder("SerialAdder (ADD)")
    BitSequence_3@{ shape: lean-r, label: "A" }
    BitSequence_4@{ shape: lean-r, label: "B" }
    SerialSubtractor("SerialSubtractor (SUB)")
    BitSequence_5@{ shape: lean-r, label: "B" }
    BitSequence_6@{ shape: lean-r, label: "A" }
    SerialSubtractor_2("SerialSubtractor (SUB)")
    Sum(["Sum"])
    Difference(["Difference"])
    Reverse(["Reverse"])
    SerialAdder e1@--> Sum
    SerialSubtractor e2@--> Difference
    SerialSubtractor_2 e3@--> Reverse
    BitSequence e4@-->|"A"| SerialAdder
    BitSequence_2 e5@-->|"B"| SerialAdder
    BitSequence_3 e6@-->|"A"| SerialSubtractor
    BitSequence_4 e7@-->|"B"| SerialSubtractor
    BitSequence_5 e8@-->|"A"| SerialSubtractor_2
    BitSequence_6 e9@-->|"B"| SerialSubtractor_2
    e1@{ step: 2 }
    e2@{ step: 2 }
    e3@{ step: 2 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 1 }
    e8@{ step: 1 }
    e9@{ step: 1 }
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2,BitSequence_3,BitSequence_4,BitSequence_5,BitSequence_6 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Sum,Difference,Reverse pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Arithmetic in their places, with the wires between them](Arithmetic.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py -a 100 -b 200
```

`-a` and `-b` are other numbers. The script prints the answers, with the first place apart:

```text
A      0 00001101    13
B      0 00000110     6
A + B  0 00010011    19
A - B  1 00000111     7
B - A  0 11111001    -7
```

The comments in the scripts explain how it is built, and the ones of `SerialAdder` and `SerialSubtractor` in the library how the elements work.
