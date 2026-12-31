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

## The same of nine NOR gates

`NOR` alone is enough for any logic, so there is a full adder of nine such gates, the one that
[Wikipedia shows](https://en.wikipedia.org/wiki/File:Full_Adder_using_NOR_gates.svg). `nor.py` makes it: `NorFullAdder` takes signals every 6
generations, and `FastNorFullAdder` every 4.

It has the same plan as the other one. In place of each half adder there is a block of four gates, which tells whether its two signals are the
same. Two of these one after the other give the sum. The first gate of a block tells that neither signal is there, and the ninth gate makes
the carry of that:

```mermaid
---
title: "NorFullAdder"
---
flowchart LR
    CarryIn(["CarryIn (CIN)"])
    A(["A"])
    B(["B"])
    subgraph First["First"]
        Nor("Nor [≥1#92;]")
        Nor_2("Nor [≥1#92;]")
        Nor_3("Nor [≥1#92;]")
        Nor_4("Nor [≥1#92;]")
    end
    subgraph Second["Second"]
        Nor_5("Nor [≥1#92;]")
        Nor_6("Nor [≥1#92;]")
        Nor_7("Nor [≥1#92;]")
        Nor_8("Nor [≥1#92;]")
    end
    Lamp@{ shape: circle, label: " " }
    Lamp_2@{ shape: circle, label: " " }
    Lamp_3@{ shape: circle, label: " " }
    Nor_9("Nor [≥1#92;]")
    Sum(["Sum"])
    Carry(["Carry"])
    Nor_8 e1@--> Sum
    Nor_9 e2@--> Carry
    Lamp e3@-->|"A"| Nor
    Lamp_2 e4@-->|"B"| Nor
    Lamp e5@-->|"A"| Nor_2
    Nor e6@-->|"B"| Nor_2
    Nor e7@-->|"A"| Nor_3
    Lamp_2 e8@-->|"B"| Nor_3
    Nor_2 e9@-->|"A"| Nor_4
    Nor_3 e10@-->|"B"| Nor_4
    Lamp_3 e11@-->|"A"| Nor_5
    Nor_4 e12@-->|"B"| Nor_5
    Lamp_3 e13@-->|"A"| Nor_6
    Nor_5 e14@-->|"B"| Nor_6
    Nor_5 e15@-->|"A"| Nor_7
    Nor_4 e16@-->|"B"| Nor_7
    Nor_6 e17@-->|"A"| Nor_8
    Nor_7 e18@-->|"B"| Nor_8
    A e19@--> Lamp
    B e20@--> Lamp_2
    CarryIn e21@--> Lamp_3
    Nor_5 e22@-->|"A"| Nor_9
    Nor e23@-->|"B"| Nor_9
    e1@{ step: 8 }
    e2@{ step: 7 }
    e3@{ step: 2 }
    e4@{ step: 2 }
    e5@{ step: 2 }
    e6@{ step: 3 }
    e7@{ step: 3 }
    e8@{ step: 2 }
    e9@{ step: 4 }
    e10@{ step: 4 }
    e11@{ step: 2 }
    e12@{ step: 5 }
    e13@{ step: 2 }
    e14@{ step: 6 }
    e15@{ step: 6 }
    e16@{ step: 5 }
    e17@{ step: 7 }
    e18@{ step: 7 }
    e19@{ step: 1 }
    e20@{ step: 1 }
    e21@{ step: 1 }
    e22@{ step: 6 }
    e23@{ step: 3 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class CarryIn,A,B,Sum,Carry pin
```

`compare.py` puts both adders side by side, in the same rhythm:

```text
period  made of         cells       size   Sum  Carry
     6  half adders       825   175 x 79   186    190
     6  NOR              1451   278 x 62   321    321
     4  half adders      2319   357 x 86   418    424
     4  NOR              2388   364 x 78   453    463
```

With half adders it is better in everything but the height, for signals 6 generations apart by far. There are three reasons:

- `XOR` is cheap in WireWorld and `NOR` is not. Two electrons that meet stop each other by themselves, so a small `Xor` has only a few cells and
  answers after 4 generations. A `Nor` has to give 1 when nothing comes, so each one has a loop with an electron of its own, and it answers
  after 9.
- The way to the sum leads through six gates in place of two. A signal that skips some of them has to wait for the others, so its
  wire gets loops.
- For signals 4 generations apart the small `Xor` is too slow. The adder of half adders needs large gates then, while the `Nor` for 4 is as
  small as the one for 6. So there the two are nearly equal. In both, the largest parts are the two crossings, each made of three large
  `Xor`.

In a chip it is the other way round: `NOR` is one of the cheapest gates, and `XOR` is made of several. The point of such a circuit is that
one kind of part is enough. The Apollo Guidance Computer was built like that.

There are no lamps on the outputs, as they would always be lit: until the first signals have gone through all the wires, the last gate gets nothing
and gives 1.

```bash
uv run wireworld run nor.py
uv run wireworld run --open nor.py -a 1 -b 1 --carry-in 0 NorFullAdder
uv run python compare.py
```
