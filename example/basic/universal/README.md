# All gates of NAND and NOR

`NAND` alone is enough to make any other gate, and so is `NOR`. So a whole computer can be built of one kind of
part, as the Apollo Guidance Computer was of `NOR`. The price is time: each gate on the way adds its own delay.

- `nand.py`: `NOT`, `AND`, `OR`, `NOR`, `XOR`, `XNOR`, `IMPLY` and `NIMPLY` made of `Nand`.
- `nor.py`: `NOT`, `OR`, `AND`, `NAND`, `XNOR`, `XOR`, `NIMPLY` and `IMPLY` made of `Nor`.
- `mixed.py`: `AND` and `OR` made of one gate of each kind.
- `gates.py`: what they share. A gate is a function there, which takes signals and returns a signal, so
  others are made as in `not_(nand(a, b))`.

This is `XOR` of four `NAND`. The dots go along the wires as the signals do:

```mermaid
---
title: "NandXor"
---
flowchart LR
    A(["A"])
    B(["B"])
    Alarm@{ shape: dbl-circ, label: " " }
    Alarm_2@{ shape: dbl-circ, label: " " }
    Nand("Nand [#amp;#92;]")
    Nand_2("Nand [#amp;#92;]")
    Nand_3("Nand [#amp;#92;]")
    Nand_4("Nand [#amp;#92;]")
    Y(["Y"])
    Nand_4 e1@--> Y
    A e2@--> Alarm
    B e3@--> Alarm_2
    Alarm e4@-->|"A"| Nand
    Alarm_2 e5@-->|"B"| Nand
    Alarm e6@-->|"A"| Nand_2
    Nand e7@-->|"B"| Nand_2
    Nand e8@-->|"A"| Nand_3
    Alarm_2 e9@-->|"B"| Nand_3
    Nand_2 e10@-->|"A"| Nand_4
    Nand_3 e11@-->|"B"| Nand_4
    e1@{ step: 5 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    e4@{ step: 2 }
    e5@{ step: 2 }
    e6@{ step: 2 }
    e7@{ step: 3 }
    e8@{ step: 3 }
    e9@{ step: 2 }
    e10@{ step: 4 }
    e11@{ step: 4 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Alarm,Alarm_2 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A,B,Y pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of NandXor in their places, with the wires between them](NandXor.svg)

```bash
uv run nand.py
uv run wirematrix open nand.py NandXor
uv run wirematrix check nand.py nor.py mixed.py
uv run wirematrix export nand.py --format rle
uv run wirematrix export nand.py --format png
```

The script prints the tables of truth, taken from the simulation, of all the gates or of the ones named after the script:

```text
NandXor  gates: 4   00 -> 0,  01 -> 1,  10 -> 1,  11 -> 0
```

The rings on the wires of inputs are alarms, lamps that stay lit after a signal. There is none on the output: the gates
send signals without any inputs too, so it would always be lit.

The gates work in the generations 0, 4, 8 and so on, and the first right value comes to `Y` after the delay
that the script prints. What comes before it is from the wires that were empty at the start.
