# Half adder

It adds two bits: `Sum` is `A` xor `B`, and `Carry` is `A` and `B`. Both gates need both inputs, so two wires
have to cross, which is what `Cross` is for.

| `A` | `B` | `Carry` | `Sum` |
| --- | --- | ------- | ----- |
| 0   | 0   | 0       | 0     |
| 0   | 1   | 0       | 1     |
| 1   | 0   | 0       | 1     |
| 1   | 1   | 1       | 0     |

This is where logic becomes arithmetic. It is only a half, as it has no place for a carry from the digit before: two of
them make a [full adder](../full-adder).

`circuit.py` has it twice, made by the same function:

- `HalfAdder` takes signals 5 or more generations apart.
- `ClockedHalfAdder` takes them every 4 generations, in the rhythm of `Nand`, `Nor` and `Not`. More sums come in the same
  time, but the circuit is larger, and each of them takes longer.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "HalfAdder"
---
flowchart LR
    A(["A"])
    B(["B"])
    Xor("Xor [=1]")
    And("And [#amp;]")
    Lamp@{ shape: circle, label: " " }
    Lamp_2@{ shape: circle, label: " " }
    Lamp_3@{ shape: circle, label: " " }
    Lamp_4@{ shape: circle, label: " " }
    Sum(["Sum"])
    Carry(["Carry"])
    Lamp_3 e1@--> Sum
    Lamp_4 e2@--> Carry
    Lamp e3@-->|"A"| Xor
    Lamp_2 e4@-->|"B"| Xor
    Lamp e5@-->|"A"| And
    Lamp_2 e6@-->|"B"| And
    A e7@--> Lamp
    B e8@--> Lamp_2
    Xor e9@--> Lamp_3
    And e10@--> Lamp_4
    e1@{ step: 4 }
    e2@{ step: 4 }
    e3@{ step: 2 }
    e4@{ step: 2 }
    e5@{ step: 2 }
    e6@{ step: 2 }
    e7@{ step: 1 }
    e8@{ step: 1 }
    e9@{ step: 3 }
    e10@{ step: 3 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A,B,Sum,Carry pin
```

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py HalfAdder
uv run wireworld run --open circuit.py -a 1 -b 0 ClockedHalfAdder
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format png
```

The rings on the wires of inputs and outputs are lamps: an electron stays in each one that a signal has passed, so
Golly shows both numbers and the result when all the other electrons are gone.

`run` prints the results, taken from the simulation. With names of circuits after the script, only these are made. `-a` and `-b`
are the bits to add, and without them it prints the whole table. In Golly, both start with 1 + 1 then.
