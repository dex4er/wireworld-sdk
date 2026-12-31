# Full adder

It adds two bits and the carry of a lower position, as we do on paper, digit by digit. It is made of two half adders, and an
`Or` for their carries, as there is never more than one.

Four of them in a row add numbers from 0 to 15. The carry goes through them one after another like a wave, so this is called
a ripple-carry adder.

`circuit.py` has:

- `HalfAdder`, an element of this project. It is made of elements of the library with `Composite`, and used like a
  gate. It has two shapes, for signals 5 or more generations apart, and one with a clock inside, for
  signals each 4 generations.
- `FullAdder` takes signals 5 or more generations apart.
- `ClockedFullAdder` has `period=4`, so the shape of `HalfAdder` with a clock is chosen. It is larger and takes longer
  to answer, but it works together with `Nand`, `Nor` and `Not`, which have the same clock.

`four_bits.py` makes `FullAdder` an element in the same way, and joins four of them: the carry of each one goes to
the next. `Adder` and `ClockedAdder` add two numbers from 0 to 15. The bits of the result do not leave together: a
higher one waits for the carry of the lower ones, so it comes later.

This is the full adder. The dots go along the wires as the signals do:

```mermaid
---
title: "FullAdder"
---
flowchart LR
    CarryIn(["CarryIn (CIN)"])
    A(["A"])
    B(["B"])
    HalfAdder("HALF ADDER 1")
    HalfAdder_2("HALF ADDER 2")
    Or("Or [≥1]")
    Lamp@{ shape: circle, label: " " }
    Lamp_2@{ shape: circle, label: " " }
    Lamp_3@{ shape: circle, label: " " }
    Lamp_4@{ shape: circle, label: " " }
    Lamp_5@{ shape: circle, label: " " }
    Sum(["Sum"])
    Carry(["Carry"])
    Lamp_4 e1@--> Sum
    Lamp_5 e2@--> Carry
    Lamp e3@-->|"A"| HalfAdder
    Lamp_2 e4@-->|"B"| HalfAdder
    Lamp_3 e5@-->|"A"| HalfAdder_2
    HalfAdder e6@-->|"Sum → B"| HalfAdder_2
    HalfAdder_2 e7@-->|"Carry → A"| Or
    HalfAdder e8@-->|"Carry → B"| Or
    A e9@--> Lamp
    B e10@--> Lamp_2
    CarryIn e11@--> Lamp_3
    HalfAdder_2 e12@-->|"Sum →"| Lamp_4
    Or e13@--> Lamp_5
    e1@{ step: 5 }
    e2@{ step: 6 }
    e3@{ step: 2 }
    e4@{ step: 2 }
    e5@{ step: 2 }
    e6@{ step: 3 }
    e7@{ step: 4 }
    e8@{ step: 3 }
    e9@{ step: 1 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 4 }
    e13@{ step: 5 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class CarryIn,A,B,Sum,Carry pin
```

And these are four of them in a row:

```mermaid
---
title: "Adder"
---
flowchart LR
    CarryIn(["CarryIn (CIN)"])
    A0(["A0"])
    B0(["B0"])
    A1(["A1"])
    B1(["B1"])
    A2(["A2"])
    B2(["B2"])
    A3(["A3"])
    B3(["B3"])
    Lamp@{ shape: circle, label: " " }
    FullAdder("FullAdder")
    Lamp_2@{ shape: circle, label: " " }
    Lamp_3@{ shape: circle, label: " " }
    Lamp_4@{ shape: circle, label: " " }
    FullAdder_2("FullAdder")
    Lamp_5@{ shape: circle, label: " " }
    Lamp_6@{ shape: circle, label: " " }
    Lamp_7@{ shape: circle, label: " " }
    FullAdder_3("FullAdder")
    Lamp_8@{ shape: circle, label: " " }
    Lamp_9@{ shape: circle, label: " " }
    Lamp_10@{ shape: circle, label: " " }
    FullAdder_4("FullAdder")
    Lamp_11@{ shape: circle, label: " " }
    Lamp_12@{ shape: circle, label: " " }
    Lamp_13@{ shape: circle, label: " " }
    Lamp_14@{ shape: circle, label: " " }
    S0(["S0"])
    S1(["S1"])
    S2(["S2"])
    S3(["S3"])
    Carry(["Carry"])
    Lamp_4 e1@--> S0
    Lamp_7 e2@--> S1
    Lamp_10 e3@--> S2
    Lamp_13 e4@--> S3
    Lamp_14 e5@--> Carry
    CarryIn e6@--> Lamp
    Lamp_2 e7@-->|"A"| FullAdder
    Lamp_3 e8@-->|"B"| FullAdder
    Lamp e9@-->|"CarryIn"| FullAdder
    A0 e10@--> Lamp_2
    B0 e11@--> Lamp_3
    FullAdder e12@-->|"Sum →"| Lamp_4
    Lamp_5 e13@-->|"A"| FullAdder_2
    Lamp_6 e14@-->|"B"| FullAdder_2
    FullAdder e15@-->|"Carry → CarryIn"| FullAdder_2
    A1 e16@--> Lamp_5
    B1 e17@--> Lamp_6
    FullAdder_2 e18@-->|"Sum →"| Lamp_7
    Lamp_8 e19@-->|"A"| FullAdder_3
    Lamp_9 e20@-->|"B"| FullAdder_3
    FullAdder_2 e21@-->|"Carry → CarryIn"| FullAdder_3
    A2 e22@--> Lamp_8
    B2 e23@--> Lamp_9
    FullAdder_3 e24@-->|"Sum →"| Lamp_10
    Lamp_11 e25@-->|"A"| FullAdder_4
    Lamp_12 e26@-->|"B"| FullAdder_4
    FullAdder_3 e27@-->|"Carry → CarryIn"| FullAdder_4
    A3 e28@--> Lamp_11
    B3 e29@--> Lamp_12
    FullAdder_4 e30@-->|"Sum →"| Lamp_13
    FullAdder_4 e31@-->|"Carry →"| Lamp_14
    e1@{ step: 4 }
    e2@{ step: 5 }
    e3@{ step: 6 }
    e4@{ step: 7 }
    e5@{ step: 7 }
    e6@{ step: 1 }
    e7@{ step: 2 }
    e8@{ step: 2 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 3 }
    e13@{ step: 2 }
    e14@{ step: 2 }
    e15@{ step: 3 }
    e16@{ step: 1 }
    e17@{ step: 1 }
    e18@{ step: 4 }
    e19@{ step: 2 }
    e20@{ step: 2 }
    e21@{ step: 4 }
    e22@{ step: 1 }
    e23@{ step: 1 }
    e24@{ step: 5 }
    e25@{ step: 2 }
    e26@{ step: 2 }
    e27@{ step: 5 }
    e28@{ step: 1 }
    e29@{ step: 1 }
    e30@{ step: 6 }
    e31@{ step: 6 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5,Lamp_6,Lamp_7,Lamp_8,Lamp_9,Lamp_10,Lamp_11,Lamp_12,Lamp_13,Lamp_14 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class CarryIn,A0,B0,S0,A1,B1,S1,A2,B2,S2,A3,B3,S3,Carry pin
```

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py FullAdder
uv run wireworld run --open circuit.py -a 1 -b 0 --carry-in 1 ClockedFullAdder
uv run wireworld run --open four_bits.py -a 6 -b 7 Adder
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format png
```

The rings on the wires of inputs and outputs are lamps: an electron stays in each one that a signal has passed, so
Golly shows both numbers and the result when all the other electrons are gone.

`run` prints the results, taken from the simulation. With names of circuits after the script, only these are made.
`-a`, `-b` and, in `circuit.py`, `--carry-in` are the numbers to add. Without them `run` prints a table, and in Golly the circuits of
`circuit.py` start with 1 + 1 + 1, and the ones of `four_bits.py` with 15 + 1, where the carry goes through all the bits.

`check` of `four_bits.py` takes a while, mostly for `ClockedAdder` in the built-in simulator. `--engine bgolly` is faster.
