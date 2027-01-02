# Interrupt

Four devices call a processor, sometimes all at once, and a display shows which one of them is heard: the one with the highest number.

![The display shows 3, 2, 3, 1, 3, 2, 3 and 0, as the lamps of the devices go on and off](interrupt.gif)

A key is pressed, a disk is ready, a clock ticks. Such things do not wait until a program asks for them, so each device has a wire to call the processor, which leaves its work for a moment. This is an
interrupt. When more than one calls, the most important one goes first. The circuit that finds it is a priority encoder, `PriorityEncoder` in the library:

| `D3` | `D2` | `D1` | `D0` | Number | `V` |
| ---- | ---- | ---- | ---- | ------ | --- |
| 0    | 0    | 0    | 0    | 0      | 0   |
| 0    | 0    | 0    | 1    | 0      | 1   |
| 0    | 0    | 1    | any  | 1      | 1   |
| 0    | 1    | any  | any  | 2      | 1   |
| 1    | any  | any  | any  | 3      | 1   |

The 0 is there twice. Only `V`, the lamp `CALL`, tells a call of the device 0 from silence.

A counter plays the devices here, and the one with the highest priority calls the most often. So 2 is heard until 3 comes in between, and then it is the turn of 2 again. The devices 1 and 0 wait even longer:

```text
device 3   . # . # . # . # . # . # . # . #
device 2   . . # # . . # # . . # # . . # #
device 1   . . . . # # # # . . . . # # # #
device 0   . . . . . . . . # # # # # # # #
display    0 3 2 3 1 3 2 3 0 3 2 3 1 3 2 3
```

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Interrupt"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    PriorityEncoder("PriorityEncoder [HPRI/BIN]")
    SevenSegment("SevenSegment")
    FlipFlopT("FlipFlopT")
    Lamp@{ shape: circle, label: "3" }
    And("And [#amp;]")
    FlipFlopT_2("FlipFlopT")
    Lamp_2@{ shape: circle, label: "2" }
    And_2("And [#amp;]")
    FlipFlopT_3("FlipFlopT")
    Lamp_3@{ shape: circle, label: "1" }
    And_3("And [#amp;]")
    FlipFlopT_4("FlipFlopT")
    Lamp_4@{ shape: circle, label: "0" }
    Lamp_5@{ shape: circle, label: "CALL" }
    V(["V"])
    Lamp_5 e1@--> V
    Lamp_4 e2@-->|"D0"| PriorityEncoder
    Lamp_3 e3@-->|"D1"| PriorityEncoder
    Lamp_2 e4@-->|"D2"| PriorityEncoder
    Lamp e5@-->|"D3"| PriorityEncoder
    PriorityEncoder e6@-->|"A0 → B1"| SevenSegment
    PriorityEncoder e7@-->|"A1 → B2"| SevenSegment
    Clock e8@--> FlipFlopT
    FlipFlopT e9@--> Lamp
    Clock e10@-->|"A"| And
    FlipFlopT e11@-->|"B"| And
    And e12@--> FlipFlopT_2
    FlipFlopT_2 e13@--> Lamp_2
    And e14@-->|"A"| And_2
    FlipFlopT_2 e15@-->|"B"| And_2
    And_2 e16@--> FlipFlopT_3
    FlipFlopT_3 e17@--> Lamp_3
    And_2 e18@-->|"A"| And_3
    FlipFlopT_3 e19@-->|"B"| And_3
    And_3 e20@--> FlipFlopT_4
    FlipFlopT_4 e21@--> Lamp_4
    PriorityEncoder e22@-->|"V →"| Lamp_5
    e1@{ step: 11 }
    e2@{ step: 9 }
    e3@{ step: 7 }
    e4@{ step: 5 }
    e5@{ step: 3 }
    e6@{ step: 10 }
    e7@{ step: 10 }
    e8@{ step: 1 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 2 }
    e12@{ step: 3 }
    e13@{ step: 4 }
    e14@{ step: 3 }
    e15@{ step: 4 }
    e16@{ step: 5 }
    e17@{ step: 6 }
    e18@{ step: 5 }
    e19@{ step: 6 }
    e20@{ step: 7 }
    e21@{ step: 8 }
    e22@{ step: 10 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class V pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Interrupt in their places, with the wires between them](Interrupt.svg)

```bash
uv run wirematrix open circuit.py
```

A tick takes 768 generations, and after 16 ticks everything begins anew. The digit follows the lamps at the top later, as the light needs several hundred generations to fill the bars. The same in the terminal, without the cells:

```bash
uv run wirematrix run --show --rate 768 circuit.py
```

The comments in `circuit.py` explain how it is built, and the ones of `PriorityEncoder` in the library tell why no wires cross in it.
