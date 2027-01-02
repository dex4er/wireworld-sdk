# Flip-flop

An RS flip-flop is the simplest memory: it keeps one bit. A gate forgets its result as soon as its inputs are gone,
while a flip-flop stays on or off until someone changes it.

| `S` | `R` | `Q`                  |
| --- | --- | -------------------- |
|     |     | as it was            |
| 1   |     | 1, `S` is for set    |
|     | 1   | 0, `R` is for reset  |
| 1   | 1   | 0, as the reset wins |

It is good for noting that something has happened, such as an alarm or a request. It is also what registers and the
memory of a computer are built from.

What it remembers is an electron in a loop. `S` puts it in, `R` takes it out, and as long as it goes around, one
signal after another comes out on `Q`.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "FlipFlopFor6"
---
flowchart LR
    S(["S"])
    R(["R"])
    FlipFlopRS("FlipFlopRS")
    Q(["Q"])
    FlipFlopRS e1@--> Q
    S e2@-->|"S"| FlipFlopRS
    R e3@-->|"R"| FlipFlopRS
    e1@{ step: 2 }
    e2@{ step: 1 }
    e3@{ step: 1 }
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class S,R,Q pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of FlipFlopFor6 in their places, with the wires between them](FlipFlopFor6.svg)

```bash
uv run circuit.py
uv run circuit.py -s '.#....#' -r '....#'
uv run wirematrix open circuit.py FlipFlopFor6
```

The script prints what comes in and what comes out, and `#` is a signal:

```text
S ..#........##.....#.
R .......#.......#..#.
Q ..#####....####.....
```

In Golly these signals come to the flip-flop one after another. Run it slowly and look at the loop. Then give
it other signals with `-s` and `-r`, and see what the flip-flop makes of them.

There are two of them. `FlipFlopFor6` has a loop of 6 cells, so it works in a rhythm of 6 generations. `FlipFlopFor4` is
faster, but it needs a second loop to be ready for `R` in time, so it is larger. The comments in `circuit.py` explain how
both are built.
