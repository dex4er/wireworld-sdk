# Addition

Two digits and their sum on three displays, as on a pocket calculator. Then come the next two digits, 11 sums in a circle.

![1 and 2 are 3, 5 and 4 are 9, and so on](addition.gif)

The adder is a single one, and it gets both numbers bit by bit, the lowest bit first. That is enough for numbers of any length, but nobody can read such a number. So between the wires and the
displays there are registers with a serial input and parallel outputs, `Deserializer` in the library. Each of them collects the bits that pass, and when the clock says that the number is complete, it gives all four at once to its
display and keeps them until the next time. There are three, for both numbers and for the sum:

| on the wire, the first bit at the left | bits of 8, 4, 2, 1 | digit |
| -------------------------------------- | ------------------ | ----- |
| `1 0 1 0`                              | 0 1 0 1            | 5     |
| `0 0 1 0`                              | 0 1 0 0            | 4     |
| `1 0 0 1`                              | 1 0 0 1            | 9     |

Such registers are in many devices. A microcontroller with a few pins can drive a long row of digits with them, as it needs the same three wires for any number of them.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Addition"
---
flowchart LR
    BitSequence@{ shape: lean-r, label: "A" }
    BitSequence_2@{ shape: lean-r, label: "B" }
    Clock@{ shape: hourglass, label: "Clock" }
    SerialAdder("SerialAdder (+)")
    Deserializer("Deserializer")
    SevenSegment("SevenSegment")
    Deserializer_2("Deserializer")
    SevenSegment_2("SevenSegment")
    Deserializer_3("Deserializer")
    SevenSegment_3("SevenSegment")
    Plus("Plus")
    Equals("Equals")
    S(["S"])
    SerialAdder e1@--> S
    BitSequence e2@-->|"A"| SerialAdder
    BitSequence_2 e3@-->|"B"| SerialAdder
    BitSequence e4@-->|"D"| Deserializer
    Clock e5@-->|"C"| Deserializer
    Deserializer e6@-->|"Q0 → B1"| SevenSegment
    Deserializer e7@-->|"Q1 → B2"| SevenSegment
    Deserializer e8@-->|"Q2 → B4"| SevenSegment
    Deserializer e9@-->|"Q3 → B8"| SevenSegment
    BitSequence_2 e10@-->|"D"| Deserializer_2
    Clock e11@-->|"C"| Deserializer_2
    Deserializer_2 e12@-->|"Q0 → B1"| SevenSegment_2
    Deserializer_2 e13@-->|"Q1 → B2"| SevenSegment_2
    Deserializer_2 e14@-->|"Q2 → B4"| SevenSegment_2
    Deserializer_2 e15@-->|"Q3 → B8"| SevenSegment_2
    SerialAdder e16@-->|"D"| Deserializer_3
    Clock e17@-->|"C"| Deserializer_3
    Deserializer_3 e18@-->|"Q0 → B1"| SevenSegment_3
    Deserializer_3 e19@-->|"Q1 → B2"| SevenSegment_3
    Deserializer_3 e20@-->|"Q2 → B4"| SevenSegment_3
    Deserializer_3 e21@-->|"Q3 → B8"| SevenSegment_3
    e1@{ step: 2 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 2 }
    e7@{ step: 2 }
    e8@{ step: 2 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 2 }
    e13@{ step: 2 }
    e14@{ step: 2 }
    e15@{ step: 2 }
    e16@{ step: 2 }
    e17@{ step: 1 }
    e18@{ step: 3 }
    e19@{ step: 3 }
    e20@{ step: 3 }
    e21@{ step: 3 }
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class S pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Addition in their places, with the wires between them](Addition.svg)

In the picture the three long wires at the top go from the left to the right: `A`, then `B`, and the clock below them. At each register the number crosses the wire of the clock and goes down together with its signal. The adder is at the
right, and its sum goes to the third register.

```bash
uv run wirematrix open circuit.py
```

The digits do not change all at once. The signal of the clock needs 192 generations from one register to the next one, and the light fills the bars in some hundreds more. So first `A` changes, then `B`, and
then the sum. A tick takes 1632 generations, and all the three digits stand still for most of it.

With the numbers it is like with a film in the light of a stroboscope. They go around in loops of wire, and in one tick 34 of them pass. But the loops have 11, and the clock looks only once in a tick. So it sees just the next one each
time.

The plus and the equals sign are made of the same bars as the digits. They are always lit, as each of them has a small clock of its own that gives a signal every 3 generations.

Other sums can be given, up to 11 of them. The digits go up to F, and the sum has to be a single digit as well:

```bash
uv run wirematrix open circuit.py --sums '4+5 7+8 A+3'
```

The comments in `circuit.py` explain how it is built, the ones in `signs.py` tell about the signs, and the ones of `Deserializer` in the library how the bits get to their places. To add digits that you type, see [arithmetic](../../cpu/arithmetic).
