# Seven-segment display

A counter of 4 bits, and a display of seven bars that shows each number as a digit, from 0 to 9 and then from A to F.

![The display counts from 1 to F and to 0](seven-segment.gif)

At the top there are the clock and the counter, with a T flip-flop for each bit. The wires go down from them to the display, which is
a single element of the library, `SevenSegment`. In its upper part a pulse goes from the left to the right and waits in each stage
that has a 1 above it: 1, 2, 4 or 8 steps. Then it goes back along seven loops of wire. Each of them holds the table of one bar, 16
bits that go around, and the moment when the pulse comes decides which bit is taken. The flip-flop above the loop keeps it, and the bar is
lit until the next digit. The small ring below the loop doubles the number of electrons, so that the bar is bright.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "SevenSegment"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    SevenSegment("SevenSegment")
    FlipFlopT("FlipFlopT (1)")
    And("And [#amp;]")
    FlipFlopT_2("FlipFlopT (2)")
    And_2("And [#amp;]")
    FlipFlopT_3("FlipFlopT (4)")
    And_3("And [#amp;]")
    FlipFlopT_4("FlipFlopT (8)")
    FlipFlopT e1@-->|"B1"| SevenSegment
    FlipFlopT_2 e2@-->|"B2"| SevenSegment
    FlipFlopT_3 e3@-->|"B4"| SevenSegment
    FlipFlopT_4 e4@-->|"B8"| SevenSegment
    Clock e5@--> FlipFlopT
    Clock e6@-->|"A"| And
    FlipFlopT e7@-->|"B"| And
    And e8@--> FlipFlopT_2
    And e9@-->|"A"| And_2
    FlipFlopT_2 e10@-->|"B"| And_2
    And_2 e11@--> FlipFlopT_3
    And_2 e12@-->|"A"| And_3
    FlipFlopT_3 e13@-->|"B"| And_3
    And_3 e14@--> FlipFlopT_4
    e1@{ step: 2 }
    e2@{ step: 4 }
    e3@{ step: 6 }
    e4@{ step: 8 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 2 }
    e8@{ step: 3 }
    e9@{ step: 3 }
    e10@{ step: 4 }
    e11@{ step: 5 }
    e12@{ step: 5 }
    e13@{ step: 6 }
    e14@{ step: 7 }
```

These are the same parts where they really are, with the ways of the wires:

![The parts of SevenSegment in their places, with the wires between them](SevenSegment.svg)

```bash
uv run wirematrix open circuit.py
```

A tick takes 768 generations. The display starts with a 0, and the 1 is complete about 940 generations after the start. After 16 ticks
everything begins anew.

There is a second one with signals 4 generations apart, `period4.py`. The digits do not change any faster, as most of the time goes to the light, which
moves by one cell in a generation in both. The bars are a little darker too. But there is a nice effect when Golly runs faster and shows only every 8th, 64th or 512th
generation. The light seems to stand still in `period4.py`, and it flickers in `circuit.py`. All these numbers are multiples of 4, so each electron
has moved just to the place of the next one, and the picture is the same. None of them is a multiple of 3, the distance between the electrons in `circuit.py`.

```bash
uv run wirematrix open period4.py
```

The comments in `circuit.py` explain how the counter is built, and the ones of `SevenSegmentDecoder` in the library tell about the
display. The thick bars and the rings are borrowed from a countdown from 9 to 0. It is built around the ROM of
[the Wireworld computer](https://www.quinapalus.com/wi-index.html) by David Moore and Mark Owen, whose displays have such bars too.
