# XOR

`XOR` is 1 when its inputs are different, as the light on a staircase with a switch at each end. It gives the last digit of
a sum, and it tells whether two bits differ. In WireWorld it is made of electrons that stop each other when they meet.

This is also a project to start from. Copy the directory, and set the path of `wireworld-sdk` in `pyproject.toml`.

- `circuit.py`: a XOR gate with wires, labels and lamps, which are the rings that stay lit after a signal. It simulates itself and writes `XorWires.mc`.
  `-a` and `-b` are its inputs, 1 and 0 without them.
- `xor_gate.py`: the gate alone, with a signal on one of its inputs. It prints the output from `logic()` and
  writes `Xor.mc`.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "XorWires"
---
flowchart LR
    A(["A"])
    B(["B"])
    Xor("Xor [=1]")
    Lamp@{ shape: circle, label: " " }
    Lamp_2@{ shape: circle, label: " " }
    Lamp_3@{ shape: circle, label: " " }
    Y(["Y"])
    Lamp_3 e1@--> Y
    Lamp e2@-->|"A"| Xor
    Lamp_2 e3@-->|"B"| Xor
    A e4@--> Lamp
    B e5@--> Lamp_2
    Xor e6@--> Lamp_3
    e1@{ step: 4 }
    e2@{ step: 2 }
    e3@{ step: 2 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 3 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A,B,Y pin
```

```bash
uv run python xor_gate.py
uv run wireworld run circuit.py
uv run wireworld run circuit.py -a 1 -b 1
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format mc
uv run wireworld export circuit.py --format png --generations 12
uv run wireworld export circuit.py --format text
```
