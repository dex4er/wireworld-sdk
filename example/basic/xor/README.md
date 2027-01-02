# XOR

`XOR` is 1 when its inputs are different, as the light on a staircase with a switch at each end. It gives the last digit of
a sum, and it tells whether two bits differ. In WireWorld it is made of electrons that stop each other when they meet.

This is also a project to start from. Copy the directory, and set the path of `wirematrix` in `pyproject.toml`.

- `circuit.py`: a XOR gate with wires, labels and alarms, which are the rings that stay lit after a signal. It simulates itself and writes `XorWires.rle`.
  `-a` and `-b` are its inputs, 1 and 0 without them.
- `xor_gate.py`: the gate alone, with a signal on one of its inputs. It prints the output from `logic()` and
  writes `Xor.rle`.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "XorWires"
---
flowchart LR
    A(["A"])
    B(["B"])
    Xor("Xor [=1]")
    Alarm@{ shape: dbl-circ, label: " " }
    Alarm_2@{ shape: dbl-circ, label: " " }
    Alarm_3@{ shape: dbl-circ, label: " " }
    Y(["Y"])
    Alarm_3 e1@--> Y
    Alarm e2@-->|"A"| Xor
    Alarm_2 e3@-->|"B"| Xor
    A e4@--> Alarm
    B e5@--> Alarm_2
    Xor e6@--> Alarm_3
    e1@{ step: 4 }
    e2@{ step: 2 }
    e3@{ step: 2 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 3 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Alarm,Alarm_2,Alarm_3 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A,B,Y pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of XorWires in their places, with the wires between them](XorWires.svg)

```bash
uv run xor_gate.py
uv run circuit.py
uv run circuit.py -a 1 -b 1
uv run wirematrix check circuit.py
uv run wirematrix export circuit.py --format rle
uv run wirematrix export circuit.py --format png --generations 12
uv run wirematrix export circuit.py --format text
```
