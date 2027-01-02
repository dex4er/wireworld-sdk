# Comparator

A guessing game: is my number too low, too high, or is this it?

![The lamps answer to the guesses 8, 12, 10 and 11](comparator.gif)

`A` is the number to find, here 11, and `B` are the guesses, one after another. Three lamps tell how each of them was:

| `B` | Lamp    | The guess was |
| --- | ------- | ------------- |
| 8   | `A > B` | too low       |
| 12  | `A < B` | too high      |
| 10  | `A > B` | too low       |
| 11  | `A = B` | right         |

Each guess is in the middle of what is still possible, so 4 of them are enough for any number from 0 to 15.

A `SerialComparator` gets the bits of both numbers in pairs, the lowest ones first. Each pair that differs gives a new answer in place of the old one, so the highest one
has the last word. When all of them have come, two flip-flops take the answer and keep it for the lamps until the next guess has been compared.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Comparator"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    BitSequence@{ shape: lean-r, label: "A=11" }
    BitSequence_2@{ shape: lean-r, label: "B=8,12,10,11" }
    SerialComparator("SerialComparator")
    FlipFlopD("FlipFlopD")
    FlipFlopD_2("FlipFlopD")
    Nor("Nor [≥1#92;]")
    Lamp@{ shape: circle, label: "A#gt;B" }
    Lamp_2@{ shape: circle, label: "A#lt;B" }
    Lamp_3@{ shape: circle, label: "A=B" }
    Greater(["Greater"])
    Less(["Less"])
    Equal(["Equal"])
    Lamp e1@--> Greater
    Lamp_2 e2@--> Less
    Lamp_3 e3@--> Equal
    BitSequence e4@-->|"A"| SerialComparator
    BitSequence_2 e5@-->|"B"| SerialComparator
    Clock e6@-->|"Start"| SerialComparator
    SerialComparator e7@-->|"Greater → D"| FlipFlopD
    Clock e8@-->|"C"| FlipFlopD
    SerialComparator e9@-->|"Equal → D"| FlipFlopD_2
    Clock e10@-->|"C"| FlipFlopD_2
    FlipFlopD e11@-->|"A"| Nor
    FlipFlopD_2 e12@-->|"B"| Nor
    FlipFlopD e13@--> Lamp
    Nor e14@--> Lamp_2
    FlipFlopD_2 e15@--> Lamp_3
    e1@{ step: 4 }
    e2@{ step: 5 }
    e3@{ step: 4 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 2 }
    e8@{ step: 1 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 3 }
    e12@{ step: 3 }
    e13@{ step: 3 }
    e14@{ step: 4 }
    e15@{ step: 3 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3 lamp
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Greater,Less,Equal pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Comparator in their places, with the wires between them](Comparator.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py -a 200 -b 128,192,224,200
```

`-a` is another number, from 0 to 255, and `-b` are 1 to 4 guesses. The script prints the answers of the lamps too:

```text
A =  11, B =   8: A > B
A =  11, B =  12: A < B
A =  11, B =  10: A > B
A =  11, B =  11: A = B
```

In Golly you can read the numbers in the loops at the left. The upper one has the bits of `A`, and the lower one the four guesses.

## All the bits at once

The comparator above looks at one pair of bits at a time. In textbooks there is another one first, for numbers that come with all their bits together.
It starts with a single bit, in `one_bit.py`:

| `A` | `B` | `A < B` | `A = B` | `A > B` |
| --- | --- | ------- | ------- | ------- |
| 0   | 0   | 0       | 1       | 0       |
| 0   | 1   | 1       | 0       | 0       |
| 1   | 0   | 0       | 0       | 1       |
| 1   | 1   | 0       | 1       | 0       |

```mermaid
---
title: "OneBit"
---
flowchart LR
    A(["A"])
    B(["B"])
    Not("Not [1#92;]")
    Not_2("Not [1#92;]")
    And("And [#amp;]")
    And_2("And [#amp;]")
    Nor("Nor [≥1#92;]")
    Lamp@{ shape: circle, label: "A#lt;B" }
    Lamp_2@{ shape: circle, label: "A=B" }
    Lamp_3@{ shape: circle, label: "A#gt;B" }
    Less(["Less"])
    Equal(["Equal"])
    Greater(["Greater"])
    Lamp e1@--> Less
    Lamp_2 e2@--> Equal
    Lamp_3 e3@--> Greater
    A e4@--> Not
    B e5@--> Not_2
    Not e6@-->|"A"| And
    B e7@-->|"B"| And
    A e8@-->|"A"| And_2
    Not_2 e9@-->|"B"| And_2
    And e10@-->|"A"| Nor
    And_2 e11@-->|"B"| Nor
    And e12@--> Lamp
    Nor e13@--> Lamp_2
    And_2 e14@--> Lamp_3
    e1@{ step: 4 }
    e2@{ step: 5 }
    e3@{ step: 4 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 2 }
    e7@{ step: 1 }
    e8@{ step: 1 }
    e9@{ step: 2 }
    e10@{ step: 3 }
    e11@{ step: 3 }
    e12@{ step: 3 }
    e13@{ step: 4 }
    e14@{ step: 3 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A,B,Less,Equal,Greater pin
```

And this is where its parts are:

![The parts of OneBit in their places, with the wires between them](OneBit.svg)

For more bits, `four_bits.py` makes a chain, from the lowest bit to the highest one. Each link gets the answer for the bits below it, `G` for "greater" and `E` for "equal". It lets
it through when its own bits are the same, and makes a new one when they differ:

```mermaid
---
title: "FourBits"
---
flowchart LR
    A0(["A0"])
    B0(["B0"])
    A1(["A1"])
    B1(["B1"])
    A2(["A2"])
    B2(["B2"])
    A3(["A3"])
    B3(["B3"])
    Xor("Xor [=1]")
    Nimply("Nimply")
    Not("Not [1#92;]")
    Link("Link")
    Link_2("Link")
    Link_3("Link")
    Nor("Nor [≥1#92;]")
    Lamp@{ shape: circle, label: "A#gt;B" }
    Lamp_2@{ shape: circle, label: "A#lt;B" }
    Lamp_3@{ shape: circle, label: "A=B" }
    Greater(["Greater"])
    Less(["Less"])
    Equal(["Equal"])
    Lamp e1@--> Greater
    Lamp_2 e2@--> Less
    Lamp_3 e3@--> Equal
    A0 e4@-->|"A"| Xor
    B0 e5@-->|"B"| Xor
    Xor e6@-->|"A"| Nimply
    B0 e7@-->|"B"| Nimply
    Xor e8@--> Not
    A1 e9@-->|"A"| Link
    B1 e10@-->|"B"| Link
    Nimply e11@-->|"G"| Link
    Not e12@-->|"E"| Link
    A2 e13@-->|"A"| Link_2
    B2 e14@-->|"B"| Link_2
    Link e15@-->|"Greater → G"| Link_2
    Link e16@-->|"Equal → E"| Link_2
    A3 e17@-->|"A"| Link_3
    B3 e18@-->|"B"| Link_3
    Link_2 e19@-->|"Greater → G"| Link_3
    Link_2 e20@-->|"Equal → E"| Link_3
    Link_3 e21@-->|"Greater → A"| Nor
    Link_3 e22@-->|"Equal → B"| Nor
    Link_3 e23@-->|"Greater →"| Lamp
    Nor e24@--> Lamp_2
    Link_3 e25@-->|"Equal →"| Lamp_3
    e1@{ step: 7 }
    e2@{ step: 8 }
    e3@{ step: 7 }
    e4@{ step: 1 }
    e5@{ step: 1 }
    e6@{ step: 2 }
    e7@{ step: 1 }
    e8@{ step: 2 }
    e9@{ step: 1 }
    e10@{ step: 1 }
    e11@{ step: 3 }
    e12@{ step: 3 }
    e13@{ step: 1 }
    e14@{ step: 1 }
    e15@{ step: 4 }
    e16@{ step: 4 }
    e17@{ step: 1 }
    e18@{ step: 1 }
    e19@{ step: 5 }
    e20@{ step: 5 }
    e21@{ step: 6 }
    e22@{ step: 6 }
    e23@{ step: 6 }
    e24@{ step: 7 }
    e25@{ step: 6 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A0,B0,A1,B1,A2,B2,A3,B3,Greater,Less,Equal pin
```

And this is where its parts are:

![The parts of FourBits in their places, with the wires between them](FourBits.svg)

This is one link:

```mermaid
---
title: "Link"
---
flowchart LR
    A(["A"])
    B(["B"])
    G(["G"])
    E(["E"])
    Xor("Xor [=1]")
    Nimply("Nimply")
    Nimply_2("Nimply")
    Or("Or [≥1]")
    Nimply_3("Nimply")
    Greater(["Greater"])
    Equal(["Equal"])
    Or e1@--> Greater
    Nimply_3 e2@--> Equal
    A e3@-->|"A"| Xor
    B e4@-->|"B"| Xor
    Xor e5@-->|"A"| Nimply
    B e6@-->|"B"| Nimply
    G e7@-->|"A"| Nimply_2
    Xor e8@-->|"B"| Nimply_2
    Nimply e9@-->|"A"| Or
    Nimply_2 e10@-->|"B"| Or
    E e11@-->|"A"| Nimply_3
    Xor e12@-->|"B"| Nimply_3
    e1@{ step: 4 }
    e2@{ step: 3 }
    e3@{ step: 1 }
    e4@{ step: 1 }
    e5@{ step: 2 }
    e6@{ step: 1 }
    e7@{ step: 1 }
    e8@{ step: 2 }
    e9@{ step: 3 }
    e10@{ step: 3 }
    e11@{ step: 1 }
    e12@{ step: 2 }
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class A,B,G,E,Greater,Equal pin
```

And this is where its parts are:

![The parts of Link in their places, with the wires between them](Link.svg)

```bash
uv run wirematrix open one_bit.py -a 1 -b 0
uv run wirematrix open four_bits.py -a 11 -b 12
```

A link does what the serial comparator does with each pair of bits. So the same work is done with four links at once, or with one of them four times. `compare.py` shows what each way costs. The times are
in generations, from the first bit to the answer, and from one pair of numbers to the next one:

```text
bits  made of    cells       size  answer after  next one after
   1  gates        358    33 x 53            96              6
   2  chain        810   103 x 67           175              6
   2  serial       162    27 x 28            54             12
   3  chain       1422   138 x 67           241              6
   3  serial       162    27 x 28            60             18
   4  chain       2164   173 x 67           307              6
   4  serial       162    27 x 28            66             24
```

The chain takes a new pair of numbers in each period, and the serial one has to wait until all the bits have come. For this the chain needs many times more cells, and more with each
bit, while the serial one stays the same for numbers of any length. The answer of the chain even comes later. A signal needs about 66 generations to get through the
gates of a link, and the next link cannot start before that. In the serial one a flip-flop does the work of these gates, and it is ready for the next pair of bits after 6.

The comments in the scripts explain how they are built, and the ones of `SerialComparator` in the library tell how two numbers are compared with only two
flip-flops.
