# Counter

A counter of 8 bits with a clock inside. It has no input: it counts from 0 to 255 by itself, shows the number on 8 lamps, and
starts anew.

![The step from 127 to 128, and to 129](counter.gif)

Counters are everywhere. A processor has one to know which instruction is next, a watch counts the vibrations of its crystal
to get seconds, and a display counts rows and dots. As each bit changes half as often as the one before it, a counter also
divides the frequency of a clock.

Each bit is a T flip-flop, a memory that changes to the other state with each signal, and an `And` that makes the carry. The
lowest bit changes with each tick of the clock. The others change when all the bits below them were 1:

| Tick | 128 | 64  | 32  | 16  | 8   | 4   | 2   | 1   |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- |
| 126  |     | ●   | ●   | ●   | ●   | ●   | ●   |     |
| 127  |     | ●   | ●   | ●   | ●   | ●   | ●   | ●   |
| 128  | ●   |     |     |     |     |     |     |     |

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Counter"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    FlipFlopT("FlipFlopT")
    And("And [#amp;]")
    Lamp@{ shape: circle, label: "1" }
    FlipFlopT_2("FlipFlopT")
    And_2("And [#amp;]")
    Lamp_2@{ shape: circle, label: "2" }
    FlipFlopT_3("FlipFlopT")
    And_3("And [#amp;]")
    Lamp_3@{ shape: circle, label: "4" }
    FlipFlopT_4("FlipFlopT")
    And_4("And [#amp;]")
    Lamp_4@{ shape: circle, label: "8" }
    FlipFlopT_5("FlipFlopT")
    And_5("And [#amp;]")
    Lamp_5@{ shape: circle, label: "16" }
    FlipFlopT_6("FlipFlopT")
    And_6("And [#amp;]")
    Lamp_6@{ shape: circle, label: "32" }
    FlipFlopT_7("FlipFlopT")
    And_7("And [#amp;]")
    Lamp_7@{ shape: circle, label: "64" }
    FlipFlopT_8("FlipFlopT")
    Lamp_8@{ shape: circle, label: "128" }
    Q0(["Q0"])
    Q1(["Q1"])
    Q2(["Q2"])
    Q3(["Q3"])
    Q4(["Q4"])
    Q5(["Q5"])
    Q6(["Q6"])
    Q7(["Q7"])
    Lamp e1@--> Q0
    Lamp_2 e2@--> Q1
    Lamp_3 e3@--> Q2
    Lamp_4 e4@--> Q3
    Lamp_5 e5@--> Q4
    Lamp_6 e6@--> Q5
    Lamp_7 e7@--> Q6
    Lamp_8 e8@--> Q7
    Clock e9@--> FlipFlopT
    Clock e10@-->|"A"| And
    FlipFlopT e11@-->|"B"| And
    FlipFlopT e12@--> Lamp
    And e13@--> FlipFlopT_2
    And e14@-->|"A"| And_2
    FlipFlopT_2 e15@-->|"B"| And_2
    FlipFlopT_2 e16@--> Lamp_2
    And_2 e17@--> FlipFlopT_3
    And_2 e18@-->|"A"| And_3
    FlipFlopT_3 e19@-->|"B"| And_3
    FlipFlopT_3 e20@--> Lamp_3
    And_3 e21@--> FlipFlopT_4
    And_3 e22@-->|"A"| And_4
    FlipFlopT_4 e23@-->|"B"| And_4
    FlipFlopT_4 e24@--> Lamp_4
    And_4 e25@--> FlipFlopT_5
    And_4 e26@-->|"A"| And_5
    FlipFlopT_5 e27@-->|"B"| And_5
    FlipFlopT_5 e28@--> Lamp_5
    And_5 e29@--> FlipFlopT_6
    And_5 e30@-->|"A"| And_6
    FlipFlopT_6 e31@-->|"B"| And_6
    FlipFlopT_6 e32@--> Lamp_6
    And_6 e33@--> FlipFlopT_7
    And_6 e34@-->|"A"| And_7
    FlipFlopT_7 e35@-->|"B"| And_7
    FlipFlopT_7 e36@--> Lamp_7
    And_7 e37@--> FlipFlopT_8
    FlipFlopT_8 e38@--> Lamp_8
    e1@{ step: 3 }
    e2@{ step: 5 }
    e3@{ step: 7 }
    e4@{ step: 9 }
    e5@{ step: 11 }
    e6@{ step: 13 }
    e7@{ step: 15 }
    e8@{ step: 17 }
    e9@{ step: 1 }
    e10@{ step: 1 }
    e11@{ step: 2 }
    e12@{ step: 2 }
    e13@{ step: 3 }
    e14@{ step: 3 }
    e15@{ step: 4 }
    e16@{ step: 4 }
    e17@{ step: 5 }
    e18@{ step: 5 }
    e19@{ step: 6 }
    e20@{ step: 6 }
    e21@{ step: 7 }
    e22@{ step: 7 }
    e23@{ step: 8 }
    e24@{ step: 8 }
    e25@{ step: 9 }
    e26@{ step: 9 }
    e27@{ step: 10 }
    e28@{ step: 10 }
    e29@{ step: 11 }
    e30@{ step: 11 }
    e31@{ step: 12 }
    e32@{ step: 12 }
    e33@{ step: 13 }
    e34@{ step: 13 }
    e35@{ step: 14 }
    e36@{ step: 14 }
    e37@{ step: 15 }
    e38@{ step: 16 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5,Lamp_6,Lamp_7,Lamp_8 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Q0,Q1,Q2,Q3,Q4,Q5,Q6,Q7 pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Counter in their places, with the wires between them](Counter.svg)

```bash
uv run circuit.py
uv run circuit.py 99 100 101
uv run wirematrix open circuit.py
```

The script prints the numbers for some ticks, or for the ones that you give after the script:

```text
tick   3  . . . . . . # #    3
tick   4  . . . . . # . .    4
tick 127  . # # # # # # #  127
tick 128  # . . . . . . .  128
```

In Golly, let it run and read the lamps as a number in the binary system, with the lowest digit at the right. A tick takes 264
generations, so make it faster to see the higher digits change. All the 256 numbers take 67584 generations.

Then stop it at the generation 33500, when the lamps show 127, and run it slowly. The carry goes from the right to the left
like a wave, and the lamps change one after another. This is what limits the speed of such a counter, and the clock is just
slow enough for the last lamp. The comments in `circuit.py` explain how it is built.
