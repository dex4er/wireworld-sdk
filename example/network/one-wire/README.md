# One wire

Four telegraph operators send at the same time, and all of it goes through a single wire.

![Four letters in Morse code go from the lamps at the left through one wire to the lamps at the right](one-wire.gif)

Each operator sends a letter over and over again: `H`, `E`, `A` and `R` in Morse code. The small lamps at the left show what goes in, and the large ones at the right what comes out at
the other end.

A wire to another town is expensive, and nobody can send as fast as it could carry. So the time on it is shared. A counter goes 0, 1, 2, 3 and begins anew, and a
multiplexer puts the call of this number on the wire. At the other end a demultiplexer does the opposite, and gives each signal to the one whose turn it is:

| `S1` | `S0` | Whose signal is on the wire |
| ---- | ---- | --------------------------- |
| 0    | 0    | `D0`, for `Y0`              |
| 0    | 1    | `D1`, for `Y1`              |
| 1    | 0    | `D2`, for `Y2`              |
| 1    | 1    | `D3`, for `Y3`              |

This is [time-division multiplexing](https://en.wikipedia.org/wiki/Time-division_multiplexing). Émile Baudot built such switches for telegraphs in the 1870s, driven by
clockwork. From 1962 on, [T1 lines](https://en.wikipedia.org/wiki/T-carrier) did the same with 24 telephone calls.

Nothing on the wire tells whose signal it is. The receiver has a counter of its own, and it has to be in step with the one of the sender. If it were late by one signal, everybody would get
the call of a neighbour.

From the top to the bottom the calls are 1, 0, 2 and 3, as the wires do not cross then.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "OneWire"
---
flowchart LR
    subgraph Sender["Sender"]
        BitSequence@{ shape: lean-r, label: "S0" }
        BitSequence_2@{ shape: lean-r, label: "S1" }
        Multiplexer("Multiplexer [MUX]")
        Multiplexer_2("Multiplexer [MUX]")
        Multiplexer_3("Multiplexer [MUX]")
    end
    subgraph Receiver["Receiver"]
        BitSequence_3@{ shape: lean-r, label: "S1" }
        BitSequence_4@{ shape: lean-r, label: "S0" }
        Demultiplexer("Demultiplexer [DMUX]")
        Demultiplexer_2("Demultiplexer [DMUX]")
        Demultiplexer_3("Demultiplexer [DMUX]")
    end
    BitSequence_5@{ shape: lean-r, label: "BitSequence" }
    BitSequence_6@{ shape: lean-r, label: "BitSequence" }
    BitSequence_7@{ shape: lean-r, label: "BitSequence" }
    BitSequence_8@{ shape: lean-r, label: "BitSequence" }
    Lamp@{ shape: circle, label: "H" }
    Lamp_2@{ shape: circle, label: "E" }
    Lamp_3@{ shape: circle, label: "A" }
    Lamp_4@{ shape: circle, label: "R" }
    Lamp_5@{ shape: circle, label: "H" }
    Lamp_6@{ shape: circle, label: "E" }
    Lamp_7@{ shape: circle, label: "A" }
    Lamp_8@{ shape: circle, label: "R" }
    Y1(["Y1"])
    Y0(["Y0"])
    Y2(["Y2"])
    Y3(["Y3"])
    Lamp_5 e1@--> Y1
    Lamp_6 e2@--> Y0
    Lamp_7 e3@--> Y2
    Lamp_8 e4@--> Y3
    Lamp_2 e5@-->|"A"| Multiplexer
    Lamp e6@-->|"B"| Multiplexer
    BitSequence e7@-->|"S"| Multiplexer
    Lamp_3 e8@-->|"A"| Multiplexer_2
    Lamp_4 e9@-->|"B"| Multiplexer_2
    BitSequence e10@-->|"S"| Multiplexer_2
    Multiplexer e11@-->|"A"| Multiplexer_3
    Multiplexer_2 e12@-->|"B"| Multiplexer_3
    BitSequence_2 e13@-->|"S"| Multiplexer_3
    Multiplexer_3 e14@-->|"A"| Demultiplexer
    BitSequence_3 e15@-->|"S"| Demultiplexer
    Demultiplexer e16@-->|"Y → A"| Demultiplexer_2
    BitSequence_4 e17@-->|"S"| Demultiplexer_2
    Demultiplexer e18@-->|"Z → A"| Demultiplexer_3
    BitSequence_4 e19@-->|"S"| Demultiplexer_3
    BitSequence_5 e20@--> Lamp
    BitSequence_6 e21@--> Lamp_2
    BitSequence_7 e22@--> Lamp_3
    BitSequence_8 e23@--> Lamp_4
    Demultiplexer_2 e24@-->|"Z →"| Lamp_5
    Demultiplexer_2 e25@-->|"Y →"| Lamp_6
    Demultiplexer_3 e26@-->|"Y →"| Lamp_7
    Demultiplexer_3 e27@-->|"Z →"| Lamp_8
    e1@{ step: 7 }
    e2@{ step: 7 }
    e3@{ step: 7 }
    e4@{ step: 7 }
    e5@{ step: 2 }
    e6@{ step: 2 }
    e7@{ step: 1 }
    e8@{ step: 2 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 3 }
    e12@{ step: 3 }
    e13@{ step: 1 }
    e14@{ step: 4 }
    e15@{ step: 1 }
    e16@{ step: 5 }
    e17@{ step: 1 }
    e18@{ step: 5 }
    e19@{ step: 1 }
    e20@{ step: 1 }
    e21@{ step: 1 }
    e22@{ step: 1 }
    e23@{ step: 1 }
    e24@{ step: 6 }
    e25@{ step: 6 }
    e26@{ step: 6 }
    e27@{ step: 6 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5,Lamp_6,Lamp_7,Lamp_8 lamp
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2,BitSequence_3,BitSequence_4,BitSequence_5,BitSequence_6,BitSequence_7,BitSequence_8 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Y1,Y0,Y2,Y3 pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of OneWire in their places, with the wires between them](OneWire.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py -l UNIT
```

`-l` are the letters of the four operators, from the top to the bottom. The long ones, as `Q`, do not fit into the loops. The script prints what comes out of the wire, dot by dot:

```text
H #.#.#.#...
E #.........
A #.###.....
R #.###.#...
```

## Four people, live

`talk.py` has the same two ends of the wire, and the signals come from the keyboard. A line has the texts of all four, with `|` between them, and the answer is what the four others get:

```console
$ uv run talk.py --engine bgolly
Hello | Hi! | How are you? | SOS
0: Hello
1: Hi!
2: How are you?
3: SOS
```

A letter is a number of 8 bits, and they go one after another, from the lowest one on. So the four texts are cut into bits, mixed on the wire, and put together again:

| Signal on the wire | 1   | 2   | 3   | 4   | 5   | 6   | 7   | 8   |
| ------------------ | --- | --- | --- | --- | --- | --- | --- | --- |
| Whose it is        | 0   | 1   | 2   | 3   | 0   | 1   | 2   | 3   |
| Bit of the letter  | 1   | 1   | 1   | 1   | 2   | 2   | 2   | 2   |

`--engine model` is a simulation without WireWorld, and the default. With `wireworld` or `bgolly` each letter is made of electrons that go through the wire. `golly` shows it in its window, and there you can
see all the four texts on their way through the one wire.

A letter takes 32 signals, or 192 generations, also when only one of the four has something to say: the turns of the others stay empty. Computer networks share a wire in another way. There
each piece of data has an address with it, so nobody has to count, and who is silent takes no time.

The comments in the scripts explain how both ends are built.
