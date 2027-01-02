# Message

A word on a seven-segment display, one letter after another.

![The display spells DEADC0DE](message.gif)

At the top a clock moves a counter of 3 bits. Its number is the address for the memory below, a `Rom` of the library with 8 words of 4 bits, and
each word is a letter. The [display](../seven-segment) gets these 4 bits and makes a letter of them.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Message"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    Rom("Rom")
    SevenSegment("SevenSegment")
    FlipFlopT("FlipFlopT (1)")
    And("And [#amp;]")
    FlipFlopT_2("FlipFlopT (2)")
    And_2("And [#amp;]")
    FlipFlopT_3("FlipFlopT (4)")
    FlipFlopT e1@-->|"A0"| Rom
    FlipFlopT_2 e2@-->|"A1"| Rom
    FlipFlopT_3 e3@-->|"A2"| Rom
    Rom e4@-->|"Q0 → B1"| SevenSegment
    Rom e5@-->|"Q1 → B2"| SevenSegment
    Rom e6@-->|"Q2 → B4"| SevenSegment
    Rom e7@-->|"Q3 → B8"| SevenSegment
    Clock e8@--> FlipFlopT
    Clock e9@-->|"A"| And
    FlipFlopT e10@-->|"B"| And
    And e11@--> FlipFlopT_2
    And e12@-->|"A"| And_2
    FlipFlopT_2 e13@-->|"B"| And_2
    And_2 e14@--> FlipFlopT_3
    e1@{ step: 2 }
    e2@{ step: 4 }
    e3@{ step: 6 }
    e4@{ step: 7 }
    e5@{ step: 7 }
    e6@{ step: 7 }
    e7@{ step: 7 }
    e8@{ step: 1 }
    e9@{ step: 1 }
    e10@{ step: 2 }
    e11@{ step: 3 }
    e12@{ step: 3 }
    e13@{ step: 4 }
    e14@{ step: 5 }
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Message in their places, with the wires between them](Message.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py --text C0FFEE
```

It spells `DEADC0DE` over and over again. `--text` is another word, of 1 to 8 digits from `0` to `F`. When it is shorter than 8, its last
letter stays until the word begins anew. Two equal letters side by side look like a long one, as in `C0FFEE`.

A letter takes 768 generations. The display starts with a 0, and the first letter is complete about 780 generations after the start. Until
then a wrong one may flash for a moment, as the first bits come to the display just when it looks for them. The first letter is
shorter than the others, and from the second one on each has its full time.

In Golly you can see the word itself. The four loops in the middle, under the counter, hold the letters, one bit of each of them in a loop. The
seven loops below them hold the tables of the bars.

The comments in `circuit.py` explain how it is built, and the ones of `Rom` in the library tell how an address finds its word.
