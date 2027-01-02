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
- `HalfAdderFor4` takes them 4 or more generations apart, so it keeps up with the rhythm of `Nand`, `Nor` and `Not`. More sums come in the
  same time, but the circuit is larger, and each of them takes longer.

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
    Alarm@{ shape: dbl-circ, label: " " }
    Alarm_2@{ shape: dbl-circ, label: " " }
    Alarm_3@{ shape: dbl-circ, label: " " }
    Alarm_4@{ shape: dbl-circ, label: " " }
    Sum(["Sum"])
    Carry(["Carry"])
    Alarm_3 e1@--> Sum
    Alarm_4 e2@--> Carry
    Alarm e3@-->|"A"| Xor
    Alarm_2 e4@-->|"B"| Xor
    Alarm e5@-->|"A"| And
    Alarm_2 e6@-->|"B"| And
    A e7@--> Alarm
    B e8@--> Alarm_2
    Xor e9@--> Alarm_3
    And e10@--> Alarm_4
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
    class Alarm,Alarm_2,Alarm_3,Alarm_4 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A,B,Sum,Carry pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of HalfAdder in their places, with the wires between them](HalfAdder.svg)

```bash
uv run circuit.py
uv run circuit.py HalfAdder
uv run wirematrix open circuit.py -a 1 -b 0 HalfAdderFor4
uv run wirematrix check circuit.py
uv run wirematrix export circuit.py --format png
```

The rings on the wires of inputs and outputs are alarms, lamps that stay lit: an electron stays in each one that a signal has passed, so
Golly shows both numbers and the result when all the other electrons are gone.

The script prints the results, taken from the simulation. With names of circuits after the script, only these are made. `-a` and `-b`
are the bits to add, and without them it prints the whole table. In Golly, both start with 1 + 1 then.
