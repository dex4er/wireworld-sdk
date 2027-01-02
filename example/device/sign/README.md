# Sign

A row of letters with two words that take turns, as on a sign above the door of a shop.

![The sign changes between HELLO and WORLD](sign.gif)

[A single display](../text) can show a text only one letter after another. Here five of them stand side by side, and the whole word can be read at once.

Each display has a memory with the shapes of only two letters: the one of `HELLO` and the one of `WORLD` that belong to its place. So one
bit is enough for the whole sign. It comes from a T flip-flop, which changes with each tick of the clock.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Sign"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    FlipFlopT("FlipFlopT")
    CharacterDisplay("CharacterDisplay")
    CharacterDisplay_2("CharacterDisplay")
    CharacterDisplay_3("CharacterDisplay")
    CharacterDisplay_4("CharacterDisplay")
    CharacterDisplay_5("CharacterDisplay")
    Clock e1@--> FlipFlopT
    FlipFlopT e2@--> CharacterDisplay
    FlipFlopT e3@--> CharacterDisplay_2
    FlipFlopT e4@--> CharacterDisplay_3
    FlipFlopT e5@--> CharacterDisplay_4
    FlipFlopT e6@--> CharacterDisplay_5
    e1@{ step: 1 }
    e2@{ step: 2 }
    e3@{ step: 2 }
    e4@{ step: 2 }
    e5@{ step: 2 }
    e6@{ step: 2 }
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Sign in their places, with the wires between them](Sign.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py --first OPEN --second CLOSED
```

`--first` and `--second` are other words, of 1 to 8 characters of ASCII. The shorter one ends with spaces.

A word takes 3072 generations. It changes from the left to the right, as the bit needs about 160 generations from one letter to the next.

In Golly you can see how a display is built. The bit comes in at the top. Below it are the 15 loops of the memory in pairs, one for each pixel, with an
electron for each letter that has this pixel lit. The wires from the loops go down at both sides, and spread to the pixels at the bottom.

In [the ticker](../ticker) a text of any letters runs along such a row.

The comments in `circuit.py` explain how it is built, and the ones of `CharacterDisplay` in the library tell how a single display works.
