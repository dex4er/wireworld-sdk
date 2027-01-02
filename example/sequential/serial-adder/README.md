# Serial adder

It adds two numbers in the same way as we do on paper: one digit after another, with the carry kept in mind.

![Two numbers go around in loops, and the lamps show one column of the addition after another](serial-adder.gif)

A single full adder is enough for numbers of any length. Their bits come one after another, the lowest one first, and a D
flip-flop keeps the carry until the next pair comes. The first computers worked like this, as each gate was a vacuum tube
then.

The numbers go around in the two loops at the left, for ever. The electrons stand in a column, one for each 1. In the upper
loop the lowest bit is at the bottom, in the lower one at the top, both next to the wire to the adder.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "SerialAdder"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    BitSequence@{ shape: lean-r, label: "BitSequence" }
    BitSequence_2@{ shape: lean-r, label: "BitSequence" }
    subgraph Adder["Adder"]
        subgraph First["First"]
            Xor("Xor [=1]")
            And("And [#amp;]")
        end
        subgraph Second["Second"]
            Xor_2("Xor [=1]")
            And_2("And [#amp;]")
        end
        Or("Or [≥1]")
        FlipFlopD("FlipFlopD")
        And_3("And [#amp;]")
    end
    Lamp@{ shape: circle, label: "A" }
    Lamp_2@{ shape: circle, label: "B" }
    Lamp_3@{ shape: circle, label: "CARRY" }
    Lamp_4@{ shape: circle, label: "S" }
    S(["S"])
    Xor_2 e1@--> S
    BitSequence e2@-->|"Q → A"| Xor
    BitSequence_2 e3@-->|"Q → B"| Xor
    BitSequence e4@-->|"Q → A"| And
    BitSequence_2 e5@-->|"Q → B"| And
    And_3 e6@-->|"A"| Xor_2
    Xor e7@-->|"B"| Xor_2
    And_3 e8@-->|"A"| And_2
    Xor e9@-->|"B"| And_2
    And_2 e10@-->|"A"| Or
    And e11@-->|"B"| Or
    Or e12@-->|"D"| FlipFlopD
    Clock e13@-->|"C"| FlipFlopD
    Clock e14@-->|"A"| And_3
    FlipFlopD e15@-->|"B"| And_3
    BitSequence e16@-->|"Tap →"| Lamp
    BitSequence_2 e17@-->|"Tap →"| Lamp_2
    And_3 e18@--> Lamp_3
    Xor_2 e19@--> Lamp_4
    e1@{ step: 7 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 6 }
    e7@{ step: 2 }
    e8@{ step: 6 }
    e9@{ step: 2 }
    e10@{ step: 3 }
    e11@{ step: 2 }
    e12@{ step: 4 }
    e13@{ step: 1 }
    e14@{ step: 1 }
    e15@{ step: 5 }
    e16@{ step: 1 }
    e17@{ step: 1 }
    e18@{ step: 6 }
    e19@{ step: 7 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4 lamp
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class S pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of SerialAdder in their places, with the wires between them](SerialAdder.svg)

```bash
uv run circuit.py
uv run circuit.py -a 7 -b 15
uv run wirematrix open circuit.py -a 7 -b 15
```

The script prints the whole addition:

```text
carry   1 1 1 0 0
A       0 1 0 1 1   11
B       0 1 1 1 0   14
S       1 1 0 0 1   25
```

The lamps show it column by column, from the right to the left. A lamp that is lit is a 1. A column takes 108 generations, and
after the fifth one the addition begins anew.

`-a` and `-b` are the numbers to add, from 0 to 15. The adder itself
takes numbers of any length, and only the loops would have to be longer.

The comments in `circuit.py` explain how it is built.
