# Adding machine

It adds a number to the sum again and again, and shows each sum as a digit, from 0 to 9 and then from A to F.

![The display counts from 1 to F and to 0](adding-machine.gif)

It is a small computer that knows a single instruction. At the top there is the [accumulator](../accumulator), where the sum goes around
in a loop of wire, one bit after another. Below it four flip-flops collect the bits and give them all at once to the
[display](../seven-segment).

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "AddingMachine"
---
flowchart LR
    Memory("Memory (SUM)")
    Memory_2("Memory (+1)")
    Memory_3("Memory (WRITE)")
    SerialAdder("SerialAdder")
    SevenSegment("SevenSegment")
    FlipFlopD("FlipFlopD (1)")
    FlipFlopD_2("FlipFlopD (2)")
    FlipFlopD_3("FlipFlopD (4)")
    FlipFlopD_4("FlipFlopD (8)")
    Q(["Q"])
    FlipFlopD e1@--> Q
    SerialAdder e2@-->|"D"| Memory
    Memory_3 e3@-->|"W"| Memory
    Memory_2 e4@-->|"A"| SerialAdder
    Memory e5@-->|"Tap → B"| SerialAdder
    FlipFlopD e6@-->|"B1"| SevenSegment
    FlipFlopD_2 e7@-->|"B2"| SevenSegment
    FlipFlopD_3 e8@-->|"B4"| SevenSegment
    FlipFlopD_4 e9@-->|"B8"| SevenSegment
    FlipFlopD_2 e10@-->|"D"| FlipFlopD
    Memory_3 e11@-->|"C"| FlipFlopD
    FlipFlopD_3 e12@-->|"D"| FlipFlopD_2
    Memory_3 e13@-->|"C"| FlipFlopD_2
    FlipFlopD_4 e14@-->|"D"| FlipFlopD_3
    Memory_3 e15@-->|"C"| FlipFlopD_3
    Memory e16@-->|"Q → D"| FlipFlopD_4
    Memory_3 e17@-->|"C"| FlipFlopD_4
    e1@{ step: 6 }
    e2@{ step: 3 }
    e3@{ step: 1 }
    e4@{ step: 1 }
    e5@{ step: 2 }
    e6@{ step: 6 }
    e7@{ step: 5 }
    e8@{ step: 4 }
    e9@{ step: 3 }
    e10@{ step: 5 }
    e11@{ step: 1 }
    e12@{ step: 4 }
    e13@{ step: 1 }
    e14@{ step: 3 }
    e15@{ step: 1 }
    e16@{ step: 2 }
    e17@{ step: 1 }
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Q pin
```

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py --step 3
uv run wireworld run --open circuit.py --step 3
```

`run` prints what the display shows. It adds 1 each time, and after F there is a 0 again, as there are only 4 bits:

```text
0 1 2 3 4 5 6 7 8 9 A B C D E F 0
```

`--step` is another number to add. With `--step 3` the F is followed by a 2:

```text
0 3 6 9 C F 2 5 8 B E 1 4 7 A D 0
```

With `--step -1` it counts down.

A new digit comes every 768 generations. The first one after the 0 is complete about 1800 generations after the start.

In Golly, stop it when the four electrons in the large loop at the right get to its exit, and run it slowly. They are the signal to write the
new sum. The same signal goes to the flip-flops too, and there the bits of the old one move from the right to the left.

The comments in `circuit.py` explain how it is built.
