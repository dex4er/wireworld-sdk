# Multiplexer

Four lighthouses, and a lamp that shows one of them at a time.

![The large lamp repeats the flashes of the four small ones, one after another](multiplexer.gif)

Each lighthouse has its own rhythm, and shines on its own small lamp all the time. The multiplexer chooses which of them the large lamp repeats:

| `S1` | `S0` | The lamp shows      |
| ---- | ---- | ------------------- |
| 0    | 0    | `D0`, one flash     |
| 0    | 1    | `D1`, two flashes   |
| 1    | 0    | `D2`, three flashes |
| 1    | 1    | `D3`, a long one    |

A multiplexer is a switch without moving parts. Three with two inputs make one with four: `S0` chooses in both pairs, and `S1` takes one of the two results.
Together they are the number of the input.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Multiplexer"
---
flowchart LR
    BitSequence@{ shape: lean-r, label: "D0" }
    BitSequence_2@{ shape: lean-r, label: "D1" }
    BitSequence_3@{ shape: lean-r, label: "D2" }
    BitSequence_4@{ shape: lean-r, label: "D3" }
    BitSequence_5@{ shape: lean-r, label: "S0" }
    BitSequence_6@{ shape: lean-r, label: "S1" }
    Multiplexer("Multiplexer [MUX]")
    Multiplexer_2("Multiplexer [MUX]")
    Multiplexer_3("Multiplexer [MUX]")
    Lamp@{ shape: circle, label: " " }
    Lamp_2@{ shape: circle, label: " " }
    Lamp_3@{ shape: circle, label: " " }
    Lamp_4@{ shape: circle, label: " " }
    Lamp_5@{ shape: circle, label: "0,1,2,3" }
    Y(["Y"])
    Lamp_5 e1@--> Y
    Lamp e2@-->|"A"| Multiplexer
    Lamp_2 e3@-->|"B"| Multiplexer
    BitSequence_5 e4@-->|"S"| Multiplexer
    Lamp_3 e5@-->|"A"| Multiplexer_2
    Lamp_4 e6@-->|"B"| Multiplexer_2
    BitSequence_5 e7@-->|"S"| Multiplexer_2
    Multiplexer e8@-->|"A"| Multiplexer_3
    Multiplexer_2 e9@-->|"B"| Multiplexer_3
    BitSequence_6 e10@-->|"S"| Multiplexer_3
    BitSequence e11@--> Lamp
    BitSequence_2 e12@--> Lamp_2
    BitSequence_3 e13@--> Lamp_3
    BitSequence_4 e14@--> Lamp_4
    Multiplexer_3 e15@--> Lamp_5
    e1@{ step: 5 }
    e2@{ step: 2 }
    e3@{ step: 2 }
    e4@{ step: 1 }
    e5@{ step: 2 }
    e6@{ step: 2 }
    e7@{ step: 1 }
    e8@{ step: 3 }
    e9@{ step: 3 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 1 }
    e13@{ step: 1 }
    e14@{ step: 1 }
    e15@{ step: 4 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5 lamp
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2,BitSequence_3,BitSequence_4,BitSequence_5,BitSequence_6 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Y pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Multiplexer in their places, with the wires between them](Multiplexer.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py -c 3,0,3,1
```

`-c` are 1 to 4 numbers of lighthouses, in the order in which the lamp shows them. The script prints what the lamp does:

```text
D0  #.......
D1  #.#.....
D2  #.#.#...
D3  ####....
```

In Golly you can read the numbers in the two large loops: `S0` and `S1` have a row of electrons for each 1.

## The ones of the textbooks

In textbooks a multiplexer has an And for each input, and `S` opens one of them. This is the one with two inputs, in `textbook.py`:

```mermaid
---
title: "Textbook"
---
flowchart LR
    A(["A"])
    S(["S"])
    B(["B"])
    Not("Not [1#92;]")
    And("And [#amp;]")
    And_2("And [#amp;]")
    Or("Or [≥1]")
    Y(["Y"])
    Or e1@--> Y
    S e2@--> Not
    A e3@-->|"A"| And
    Not e4@-->|"B"| And
    S e5@-->|"A"| And_2
    B e6@-->|"B"| And_2
    And e7@-->|"A"| Or
    And_2 e8@-->|"B"| Or
    e1@{ step: 4 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    e4@{ step: 2 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 3 }
    e8@{ step: 2 }
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A,S,B,Y pin
```

And this is where its parts are:

![The parts of Textbook in their places, with the wires between them](Textbook.svg)

With four inputs each And has to know both bits of the number. `four_inputs.py` has this one, and the tree of three multiplexers for comparison:

```mermaid
---
title: "Gates"
---
flowchart LR
    D1(["D1"])
    D3(["D3"])
    S0(["S0"])
    S1(["S1"])
    D2(["D2"])
    D0(["D0"])
    Not("Not [1#92;]")
    CrossAnd("And [#amp;]")
    And("And [#amp;]")
    CrossAnd_2("And [#amp;]")
    And_2("And [#amp;]")
    CrossAnd_3("And [#amp;]")
    Not_2("Not [1#92;]")
    And_3("And [#amp;]")
    CrossAnd_4("And [#amp;]")
    Not_3("Not [1#92;]")
    And_4("And [#amp;]")
    Or("Or [≥1]")
    Or_2("Or [≥1]")
    Or_3("Or [≥1]")
    Y(["Y"])
    Or_3 e1@--> Y
    S0 e2@--> Not
    S0 e3@-->|"A"| CrossAnd
    D3 e4@-->|"B"| CrossAnd
    D1 e5@-->|"A"| And
    S0 e6@-->|"B"| And
    Not e7@-->|"A"| CrossAnd_2
    D2 e8@-->|"B"| CrossAnd_2
    Not e9@-->|"A"| And_2
    D0 e10@-->|"B"| And_2
    S1 e11@-->|"A"| CrossAnd_3
    CrossAnd e12@-->|"B"| CrossAnd_3
    S1 e13@--> Not_2
    And e14@-->|"A"| And_3
    Not_2 e15@-->|"B"| And_3
    S1 e16@-->|"A"| CrossAnd_4
    CrossAnd_2 e17@-->|"B"| CrossAnd_4
    S1 e18@--> Not_3
    Not_3 e19@-->|"A"| And_4
    And_2 e20@-->|"B"| And_4
    And_3 e21@-->|"A"| Or
    CrossAnd_3 e22@-->|"B"| Or
    CrossAnd_4 e23@-->|"A"| Or_2
    And_4 e24@-->|"B"| Or_2
    Or e25@-->|"A"| Or_3
    Or_2 e26@-->|"B"| Or_3
    e1@{ step: 6 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 2 }
    e8@{ step: 1 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 2 }
    e13@{ step: 1 }
    e14@{ step: 2 }
    e15@{ step: 2 }
    e16@{ step: 1 }
    e17@{ step: 3 }
    e18@{ step: 1 }
    e19@{ step: 2 }
    e20@{ step: 3 }
    e21@{ step: 3 }
    e22@{ step: 3 }
    e23@{ step: 4 }
    e24@{ step: 4 }
    e25@{ step: 4 }
    e26@{ step: 5 }
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class D1,D3,S0,S1,D2,D0,Y pin
```

And this is where its parts are:

![The parts of Gates in their places, with the wires between them](Gates.svg)

```bash
uv run wirematrix open textbook.py -a 1 -b 0 -s 0
uv run wirematrix open four_inputs.py -d 6 -s 2
```

`-d` are the four inputs as a number, with `D0` as its lowest bit.

The `Multiplexer` of the library does not ask which input is open. It asks what has to be changed in `B` to get `A`, which is `A xor B`, and `S` forbids the change or lets it be made. It
needs no `Not`, and each signal of `S` goes to a single gate. `compare.py` shows what this gives. The times are in generations:

```text
inputs  period  made of                 cells     size  delay
     2       6  And, Or, Not              151  24 x 22     45
     2       6  the one of the library     58  17 x 12     16
     2       4  And, Or, Not              138  24 x 19     29
     2       4  the one of the library    124  29 x 16     29
     4       6  And, Or, Not             1119  72 x 65    153
     4       6  three of the library      263  35 x 33     49
```

For four inputs the difference is the largest, as `S0` and `S1` have to cross the wires of the data to reach all the And, and in the tree no wires cross.

The comments in the scripts explain how they are built.
