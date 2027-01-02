# Ticker

A text that runs from the right to the left along a row of displays, as the news on the front of a building.

![HELLO WIREWORLD runs along six displays](ticker.gif)

[The sign](../sign) knows two words, and no more letters than it has places. This one shows a text that is longer than itself. With each tick every display takes over
the letter of its neighbour at the right.

A single wire is enough for that. A letter is not sent as a number but as a moment: a round of 96 generations has 16 places, and the place of the
signal in it tells which letter it is. The displays have their shapes in loops that go around in the same time, so the right one is just passing when
the signal comes. No wires cross, and there is no clock. What moves the text is only the time that the signal needs from one display to the next.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Ticker"
---
flowchart LR
    BitSequence@{ shape: lean-r, label: "TEXT" }
    TickerDisplay("TickerDisplay")
    TickerDisplay_2("TickerDisplay")
    TickerDisplay_3("TickerDisplay")
    TickerDisplay_4("TickerDisplay")
    TickerDisplay_5("TickerDisplay")
    TickerDisplay_6("TickerDisplay")
    BitSequence e1@--> TickerDisplay
    TickerDisplay e2@--> TickerDisplay_2
    TickerDisplay_2 e3@--> TickerDisplay_3
    TickerDisplay_3 e4@--> TickerDisplay_4
    TickerDisplay_4 e5@--> TickerDisplay_5
    TickerDisplay_5 e6@--> TickerDisplay_6
    e1@{ step: 1 }
    e2@{ step: 2 }
    e3@{ step: 3 }
    e4@{ step: 4 }
    e5@{ step: 5 }
    e6@{ step: 6 }
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence data
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Ticker in their places, with the wires between them](Ticker.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py --text "TO BE OR NOT..."
```

`--text` is another text, of 1 to 16 characters of ASCII. There can be at most 15 different ones, as the space takes the 16th place. A shorter
text ends with spaces.

A letter takes 768 generations, and it stands still for about half of them. At the start the sign is dark, and the first letter comes in at the right end. After
12288 generations the text begins anew.

In Golly you can see the text as well: the large loop at the right has an electron for each letter. In the folded wire above each display there is always one signal on its way,
the letter that its neighbour gets next.

## News from the keyboard

`news.py` has the same displays, and the text is what you type. It comes in at the right end, and what leaves the row at the left end goes to the screen:

```console
$ printf 'HELLO\nWORLD!\n' | uv run news.py --engine golly

HELLO
WORLD!
```

After `HELLO` nothing has left the row yet, so the first line is empty. The row holds six letters, and each new one pushes another one out. At the end of the input the rest runs out as well.

The shapes of the letters are in the displays from the start, and a round has only 16 places. So the sign knows the space and 15 characters more: `ADEHILMNORSTUW!`, or others with `--letters`.

`--engine golly` shows the text on its way in the window of Golly, about 8 seconds for a letter. Press `+` there to make it faster, `-` to make it slower, and space to stop it for a while, or start with another speed, as `--speed 8`. `model`, the default, is a simulation without WireWorld, and `wireworld` and `bgolly` are the cells without
a window.

The comments in the scripts explain how it is built, and the ones of `TickerDisplay` in the library tell how a single display works.
