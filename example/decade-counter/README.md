# Decade counter

A counter that goes from 0 to 9 and then begins anew, with a display of seven bars.

![The display counts from 1 to 9 and to 0](decade-counter.gif)

Four bits can count to 15. Where people read the number, a digit has to go back to 0 after 9 and give a carry to the next one. So clocks, scales and petrol pumps have a counter like this for each
digit. Its four bits are the number in BCD, binary-coded decimal.

A binary counter does nearly all of this by itself. Each bit changes when all the bits below it go from 1 to 0. Only the step after 9 is different:

|            | 8   | 4   | 2   | 1   |
| ---------- | --- | --- | --- | --- |
| 9          | 1   | 0   | 0   | 1   |
| binary, 10 | 1   | 0   | 1   | 0   |
| decimal, 0 | 0   | 0   | 0   | 0   |

The carry of the bit of 1 has to turn off the bit of 8 then, and not turn on the bit of 2. The bit of 8 itself tells which of them it is, as it is on only in 8 and 9, and after 8 there is no such carry.

## The JK flip-flop

The bits of 1, 2 and 4 are T flip-flops, which change with each signal. The bit of 8 has two different reasons to change, and each of them has an input in a JK flip-flop:

| `J` | `K` | The new state |
| --- | --- | ------------- |
| 0   | 0   | as it was     |
| 1   | 0   | 1             |
| 0   | 1   | 0             |
| 1   | 1   | the other one |

After 7 the carry comes through all the bits to `J`, and after 9 it goes straight to `K`.

## The circuit

The dots go along the wires as the signals do:

```mermaid
---
title: "DecadeCounter"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    FlipFlopT("FlipFlopT (1)")
    And("And [#amp;]")
    CrossAnd("And [#amp;]")
    Nimply("Nimply")
    FlipFlopT_2("FlipFlopT (2)")
    And_2("And [#amp;]")
    FlipFlopT_3("FlipFlopT (4)")
    And_3("And [#amp;]")
    FlipFlopJK("FlipFlopJK (8)")
    SevenSegment("SevenSegment")
    Clock e1@--> FlipFlopT
    Clock e2@-->|"A"| And
    FlipFlopT e3@-->|"B"| And
    FlipFlopJK e4@-->|"A"| CrossAnd
    And e5@-->|"B"| CrossAnd
    And e6@-->|"A"| Nimply
    FlipFlopJK e7@-->|"B"| Nimply
    Nimply e8@--> FlipFlopT_2
    Nimply e9@-->|"A"| And_2
    FlipFlopT_2 e10@-->|"B"| And_2
    And_2 e11@--> FlipFlopT_3
    And_2 e12@-->|"A"| And_3
    FlipFlopT_3 e13@-->|"B"| And_3
    And_3 e14@-->|"J"| FlipFlopJK
    CrossAnd e15@-->|"K"| FlipFlopJK
    FlipFlopT e16@-->|"B1"| SevenSegment
    FlipFlopT_2 e17@-->|"B2"| SevenSegment
    FlipFlopT_3 e18@-->|"B4"| SevenSegment
    FlipFlopJK e19@-->|"B8"| SevenSegment
    e1@{ step: 1 }
    e2@{ step: 1 }
    e3@{ step: 2 }
    e4@{ step: 5 }
    e5@{ step: 3 }
    e6@{ step: 3 }
    e7@{ step: 5 }
    e8@{ step: 6 }
    e9@{ step: 6 }
    e10@{ step: 7 }
    e11@{ step: 8 }
    e12@{ step: 8 }
    e13@{ step: 9 }
    e14@{ step: 10 }
    e15@{ step: 4 }
    e16@{ step: 2 }
    e17@{ step: 7 }
    e18@{ step: 9 }
    e19@{ step: 5 }
```

In the picture the long wire at the very top brings the bit of 8 back to the gates at the left. The one below it is the way to `K`. Both go over the whole counter, and so no wires cross.

```bash
uv run wireworld run --open circuit.py
```

A tick takes 768 generations. The display starts with a 0, and the 1 is complete about 940 generations after the start.

The comments in `circuit.py` explain how the counter is built, and the ones of `FlipFlopJK` in the library how such a flip-flop works without a wire that goes back. The display is the one of
[seven-segment](../seven-segment), which counts to F.
