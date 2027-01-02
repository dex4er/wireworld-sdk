# Register

A register of 4 bits. A flip-flop keeps one bit, and a row of them with a common clock keeps a number. A processor has
its registers for all that it works on right now: the numbers to add, the result, the place in the program.

![Digits run along the wires, and the lamps show the ones that the register keeps: 5, 8 and 0](register.gif)

| Wires     |                                                                             |
| --------- | --------------------------------------------------------------------------- |
| `D3`…`D0` | the data, a number that may be a different one each time                    |
| `C`       | the clock, whose signal tells the register to take the number that is there |
| `Q3`…`Q0` | the number that it keeps, until the next signal of the clock                |

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Register"
---
flowchart LR
    C(["C"])
    D3(["D3"])
    D2(["D2"])
    D1(["D1"])
    D0(["D0"])
    FlipFlopD("FlipFlopD")
    Lamp@{ shape: circle, label: "8" }
    FlipFlopD_2("FlipFlopD")
    Lamp_2@{ shape: circle, label: "4" }
    FlipFlopD_3("FlipFlopD")
    Lamp_3@{ shape: circle, label: "2" }
    FlipFlopD_4("FlipFlopD")
    Lamp_4@{ shape: circle, label: "1" }
    Q3(["Q3"])
    Q2(["Q2"])
    Q1(["Q1"])
    Q0(["Q0"])
    Lamp e1@--> Q3
    Lamp_2 e2@--> Q2
    Lamp_3 e3@--> Q1
    Lamp_4 e4@--> Q0
    D3 e5@-->|"D"| FlipFlopD
    C e6@-->|"C"| FlipFlopD
    FlipFlopD e7@--> Lamp
    D2 e8@-->|"D"| FlipFlopD_2
    C e9@-->|"C"| FlipFlopD_2
    FlipFlopD_2 e10@--> Lamp_2
    D1 e11@-->|"D"| FlipFlopD_3
    C e12@-->|"C"| FlipFlopD_3
    FlipFlopD_3 e13@--> Lamp_3
    D0 e14@-->|"D"| FlipFlopD_4
    C e15@-->|"C"| FlipFlopD_4
    FlipFlopD_4 e16@--> Lamp_4
    e1@{ step: 3 }
    e2@{ step: 3 }
    e3@{ step: 3 }
    e4@{ step: 3 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 2 }
    e8@{ step: 1 }
    e9@{ step: 1 }
    e10@{ step: 2 }
    e11@{ step: 1 }
    e12@{ step: 1 }
    e13@{ step: 2 }
    e14@{ step: 1 }
    e15@{ step: 1 }
    e16@{ step: 2 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class C,D3,Q3,D2,Q2,D1,Q1,D0,Q0 pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Register in their places, with the wires between them](Register.svg)

```bash
uv run circuit.py
uv run circuit.py --data 2718281828 --clock '..#...#'
uv run wirematrix open circuit.py
```

The script prints the numbers that come, the signals of the clock, and what the register has:

```text
D 314159265358979323846264338327950288
C ....#.............#.............#...
Q 000005555555555555588888888888888000
```

The digits of pi come one after another, and it takes only three of them. In Golly they wait on the wires at the left, and
the lamps at the right show 5 = 4 + 1, then 8, and go out with the 0 at the end. `--data` gives it
other digits, and `--clock` tells when it takes them.

The flip-flops stand on stairs, as the clock gets to each next one later. The comments in `circuit.py` explain why, and what
the round things before them are for.

The library has such a row as one element, `Register`, and [example/cpu/mov](../../cpu/mov) brings a number from one to another.
