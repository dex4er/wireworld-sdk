# KITT 2000

The scanner of KITT, the car of Knight Rider: a light that runs there and back over 8 lamps, with a tail behind it.

![The light runs over the lamps from the left to the right and back](kitt.gif)

Such a circuit is known as a Larson scanner. The usual one has a counter that turns on one output after another, such as the
chip 4017, and diodes, as each lamp gets light from two outputs: on the way there, and on the way back.

| In electronics                    | Here                                         |
| --------------------------------- | -------------------------------------------- |
| the counter with a clock          | a loop of wire with electrons that go around |
| two diodes at a lamp              | an `Or` gate                                 |
| a bulb that needs time to go dark | a lamp whose rings go out one after another  |

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Kitt"
---
flowchart LR
    Loop("Loop")
    Or("Or [≥1]")
    Or_2("Or [≥1]")
    Or_3("Or [≥1]")
    Or_4("Or [≥1]")
    Or_5("Or [≥1]")
    Or_6("Or [≥1]")
    Lamp@{ shape: circle, label: " " }
    Lamp_2@{ shape: circle, label: " " }
    Lamp_3@{ shape: circle, label: " " }
    Lamp_4@{ shape: circle, label: " " }
    Lamp_5@{ shape: circle, label: " " }
    Lamp_6@{ shape: circle, label: " " }
    Lamp_7@{ shape: circle, label: " " }
    Lamp_8@{ shape: circle, label: " " }
    Loop e1@-->|"There2 → A"| Or
    Loop e2@-->|"Back2 → B"| Or
    Loop e3@-->|"There3 → A"| Or_2
    Loop e4@-->|"Back3 → B"| Or_2
    Loop e5@-->|"There4 → A"| Or_3
    Loop e6@-->|"Back4 → B"| Or_3
    Loop e7@-->|"There5 → A"| Or_4
    Loop e8@-->|"Back5 → B"| Or_4
    Loop e9@-->|"There6 → A"| Or_5
    Loop e10@-->|"Back6 → B"| Or_5
    Loop e11@-->|"There7 → A"| Or_6
    Loop e12@-->|"Back7 → B"| Or_6
    Loop e13@-->|"End1 →"| Lamp
    Or e14@--> Lamp_2
    Or_2 e15@--> Lamp_3
    Or_3 e16@--> Lamp_4
    Or_4 e17@--> Lamp_5
    Or_5 e18@--> Lamp_6
    Or_6 e19@--> Lamp_7
    Loop e20@-->|"End8 →"| Lamp_8
    e1@{ step: 1 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 1 }
    e8@{ step: 1 }
    e9@{ step: 1 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 1 }
    e13@{ step: 1 }
    e14@{ step: 2 }
    e15@{ step: 2 }
    e16@{ step: 2 }
    e17@{ step: 2 }
    e18@{ step: 2 }
    e19@{ step: 2 }
    e20@{ step: 1 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5,Lamp_6,Lamp_7,Lamp_8 lamp
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Kitt in their places, with the wires between them](Kitt.svg)

```bash
uv run circuit.py
uv run wirematrix open circuit.py
```

The script prints which lamp gets light in which generation:

```text
120  . . . . # . . .
150  . . . . . # . .
180  . . . . . . # .
258  . . . . . . . #
336  . . . . . . # .
366  . . . . . # . .
```

In Golly, make it fast enough. A whole round takes 546 generations, and the light looks right when it takes one or two
seconds. The comments in `circuit.py` explain how it is built, and `loop.py` has the counter.
