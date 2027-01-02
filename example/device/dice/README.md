# Dice

An electronic die. It rolls by itself, stops from time to time, and shows its number with seven lamps.

![The die rolls from 2 over 6 and 4 to 5](dice.gif)

A clock ticks, and a generator of pseudo-random bits, the one of [pseudo-random](../../sequential/pseudo-random), decides at each tick
whether the die rolls over to the next face. So it lies for a few ticks, rolls, hesitates, and rolls again.

The die is a Johnson counter: three D flip-flops in a loop with a `Not`, which go through six states. The dots of a die go in
pairs, so four signals are enough for the lamps:

| Face | Middle | One diagonal | The other one | Sides |
| ---- | ------ | ------------ | ------------- | ----- |
| 2    |        | ●            |               |       |
| 6    |        | ●            | ●             | ●     |
| 4    |        | ●            | ●             |       |
| 5    | ●      | ●            | ●             |       |
| 3    | ●      | ●            |               |       |
| 1    | ●      |              |               |       |

This is also the order in which it rolls. The opposite faces of a die add up to 7, and no two neighbours do that here, so a
real die could roll in the same way.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Dice"
---
flowchart LR
    subgraph Logic["Logic"]
        subgraph Generator["Generator"]
            Clock@{ shape: hourglass, label: "Clock" }
            Xor("Xor [=1]")
            Not("Not [1#92;]")
            And("And [#amp;]")
            FlipFlopD("FlipFlopD")
            FlipFlopD_2("FlipFlopD")
            FlipFlopD_3("FlipFlopD")
            FlipFlopD_4("FlipFlopD")
        end
        subgraph Die["Die"]
            FlipFlopD_5("FlipFlopD")
            FlipFlopD_6("FlipFlopD")
            FlipFlopD_7("FlipFlopD")
            Not_2("Not [1#92;]")
            Not_3("Not [1#92;]")
            Nand("Nand [#amp;#92;]")
            And_2("And [#amp;]")
        end
    end
    Lamp@{ shape: circle, label: " " }
    Lamp_2@{ shape: circle, label: " " }
    Lamp_3@{ shape: circle, label: " " }
    Lamp_4@{ shape: circle, label: " " }
    Lamp_5@{ shape: circle, label: " " }
    Lamp_6@{ shape: circle, label: " " }
    Lamp_7@{ shape: circle, label: " " }
    C(["C"])
    FlipFlopD_5 e1@--> C
    FlipFlopD_3 e2@-->|"A"| Xor
    FlipFlopD_4 e3@-->|"B"| Xor
    Xor e4@--> Not
    Clock e5@-->|"A"| And
    FlipFlopD_4 e6@-->|"B"| And
    Not e7@-->|"D"| FlipFlopD
    Clock e8@-->|"C"| FlipFlopD
    FlipFlopD e9@-->|"D"| FlipFlopD_2
    Clock e10@-->|"C"| FlipFlopD_2
    FlipFlopD_2 e11@-->|"D"| FlipFlopD_3
    Clock e12@-->|"C"| FlipFlopD_3
    FlipFlopD_3 e13@-->|"D"| FlipFlopD_4
    Clock e14@-->|"C"| FlipFlopD_4
    Not_2 e15@-->|"D"| FlipFlopD_5
    And e16@-->|"C"| FlipFlopD_5
    FlipFlopD_5 e17@-->|"D"| FlipFlopD_6
    And e18@-->|"C"| FlipFlopD_6
    FlipFlopD_6 e19@-->|"D"| FlipFlopD_7
    And e20@-->|"C"| FlipFlopD_7
    FlipFlopD_7 e21@--> Not_2
    FlipFlopD_6 e22@--> Not_3
    FlipFlopD_7 e23@-->|"A"| Nand
    Not_3 e24@-->|"B"| Nand
    Not_3 e25@-->|"A"| And_2
    FlipFlopD_5 e26@-->|"B"| And_2
    FlipFlopD_5 e27@--> Lamp
    FlipFlopD_7 e28@--> Lamp_2
    Nand e29@--> Lamp_3
    And_2 e30@--> Lamp_4
    And_2 e31@--> Lamp_5
    Nand e32@--> Lamp_6
    FlipFlopD_5 e33@--> Lamp_7
    e1@{ step: 7 }
    e2@{ step: 4 }
    e3@{ step: 5 }
    e4@{ step: 6 }
    e5@{ step: 1 }
    e6@{ step: 5 }
    e7@{ step: 7 }
    e8@{ step: 1 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 3 }
    e12@{ step: 1 }
    e13@{ step: 4 }
    e14@{ step: 1 }
    e15@{ step: 10 }
    e16@{ step: 6 }
    e17@{ step: 7 }
    e18@{ step: 6 }
    e19@{ step: 8 }
    e20@{ step: 6 }
    e21@{ step: 9 }
    e22@{ step: 8 }
    e23@{ step: 9 }
    e24@{ step: 9 }
    e25@{ step: 9 }
    e26@{ step: 7 }
    e27@{ step: 7 }
    e28@{ step: 9 }
    e29@{ step: 10 }
    e30@{ step: 10 }
    e31@{ step: 10 }
    e32@{ step: 10 }
    e33@{ step: 7 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5,Lamp_6,Lamp_7 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class C pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Dice in their places, with the wires between them](Dice.svg)

```bash
uv run circuit.py
uv run wirematrix open circuit.py
```

The script prints the faces for 90 ticks, after which all begins anew. Each face comes 15 times, so the die is fair:

```text
2 2 2 2 2 6 4 5 5 3 1 1 1 2 2
6 6 6 6 6 4 5 3 3 1 2 2 2 6 6
4 4 4 4 4 5 3 1 1 2 6 6 6 4 4
```

It is not honest, though, as anyone can calculate what comes next. In Golly, let it run fast and stop it without looking: this
throw is yours. A tick takes 360 generations. When you stop in the middle of a roll, go on until all the lamps have changed.

The wire that ends at `C` is the signal for the dots at the top right and at the bottom left, the other diagonal in the table.

## Throw it yourself

`throw.py` has the same die and lamps, but no clock and no generator. The button is Enter:

```console
$ uv run throw.py

4

1
```

An electronic die with a button rolls very fast as long as the button is down, and nobody can hold it for exactly the same time twice. So the hand is what is random, not the
circuit. Here it is the time from one Enter to the next one. A line with a number, up to 99, rolls the die exactly so many times, and this is no luck at all: `6` gives always the same face again.

The number on the screen comes from the four signals for the lamps, which leave the circuit on wires of their own: `A` is worth one dot, and `B`, `C` and `D` two dots each.

`--engine model` is a simulation without WireWorld, and the default. With `wireworld` or `bgolly` the cells do it, and `golly` shows them in its window, where the
die rolls before your eyes for 15 to 20 seconds.

The comments in the scripts explain how it is built.
