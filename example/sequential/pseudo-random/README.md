# Pseudo-random numbers

A generator of numbers that look random. It has a clock inside and no input: it goes through the numbers from 0 to 14 in a
mixed order, shows them on 4 lamps, and starts anew.

![The lamps show 7, then 11, and then 13, while two bits go back over the top](pseudo-random.gif)

A circuit cannot throw a die, but it can go through its states in an order that looks as if there was none. Games use it,
synthesizers make noise of it, and GPS satellites are told apart by such codes. It is not good for secrets, as a few bits are
enough to calculate all the others.

It is a linear feedback shift register. Four D flip-flops stand in a row, and with each tick of the clock all the bits move
by one place to the right. The last two go back over the top through an `Xor` and a `Not`, and make the new first bit: it is 1
when they are the same.

| Tick | 8   | 4   | 2   | 1   | Number |
| ---- | --- | --- | --- | --- | ------ |
| 3    | ●   | ●   | ●   |     | 14     |
| 4    |     | ●   | ●   | ●   | 7      |
| 5    | ●   |     | ●   | ●   | 11     |
| 6    | ●   | ●   |     | ●   | 13     |

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Random"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    Xor("Xor [=1]")
    Not("Not [1#92;]")
    FlipFlopD("FlipFlopD")
    Lamp@{ shape: circle, label: "8" }
    FlipFlopD_2("FlipFlopD")
    Lamp_2@{ shape: circle, label: "4" }
    FlipFlopD_3("FlipFlopD")
    Lamp_3@{ shape: circle, label: "2" }
    FlipFlopD_4("FlipFlopD")
    Lamp_4@{ shape: circle, label: "1" }
    Q(["Q"])
    FlipFlopD_4 e1@--> Q
    FlipFlopD_4 e2@-->|"A"| Xor
    FlipFlopD_3 e3@-->|"B"| Xor
    Xor e4@--> Not
    Not e5@-->|"D"| FlipFlopD
    Clock e6@-->|"C"| FlipFlopD
    FlipFlopD e7@--> Lamp
    FlipFlopD e8@-->|"D"| FlipFlopD_2
    Clock e9@-->|"C"| FlipFlopD_2
    FlipFlopD_2 e10@--> Lamp_2
    FlipFlopD_2 e11@-->|"D"| FlipFlopD_3
    Clock e12@-->|"C"| FlipFlopD_3
    FlipFlopD_3 e13@--> Lamp_3
    FlipFlopD_3 e14@-->|"D"| FlipFlopD_4
    Clock e15@-->|"C"| FlipFlopD_4
    FlipFlopD_4 e16@--> Lamp_4
    e1@{ step: 5 }
    e2@{ step: 5 }
    e3@{ step: 4 }
    e4@{ step: 6 }
    e5@{ step: 7 }
    e6@{ step: 1 }
    e7@{ step: 2 }
    e8@{ step: 2 }
    e9@{ step: 1 }
    e10@{ step: 3 }
    e11@{ step: 3 }
    e12@{ step: 1 }
    e13@{ step: 4 }
    e14@{ step: 4 }
    e15@{ step: 1 }
    e16@{ step: 5 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Q pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Random in their places, with the wires between them](Random.svg)

```bash
uv run circuit.py
uv run wirematrix open circuit.py
```

The script prints all the numbers:

```text
tick  3  # # # .  14
tick  4  . # # #   7
tick  5  # . # #  11
tick  6  # # . #  13
```

The only number that never comes is 15. All ones would give one more 1, so the circuit would stay there for ever.

In Golly a tick takes 264 generations, and the whole round 3960. Look at the wires over the top: they carry the two bits that
decide about the next number, long before the tick comes. The last bit also leaves the circuit on `Q`, as a stream of random
bits. The comments in `circuit.py` explain how it is built.

## Numbers on demand

`draw.py` asks the generator for a number each time you press Enter. A line with a number, up to 15, tells how large it can be, so 6 is a die:

```console
$ uv run draw.py

12

13
6
5
```

Each number is made of four bits that leave the circuit on `Q`, one with each tick. An empty line gives them as they are, from 0 to 14. For the range from 1 to 6 those from 12 on are
thrown away, or some faces would come more often than others.

Start it again, and it gives the same numbers. A game can be played once more in this way, but nobody should make a password of them.

`--engine model` is a simulation without WireWorld, and the default. With `wireworld` or `bgolly` the cells do it, and `golly` shows them in its window. Look at the
lamps there: they know each number three ticks before you do.
