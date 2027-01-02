# Text

A text on a display of 3 x 5 pixels, one letter after another.

![The display shows HELLO WIREWORLD](text.gif)

A [seven-segment display](../seven-segment) is made for digits, and there are only a few letters that it can show. With pixels any sign is
possible. At the top a clock moves a counter of 4 bits. Its number tells the display which of 16 letters to show.

The `CharacterDisplay` of the library has two parts. The upper one is a memory with the shapes, 15 bits for each letter. The lower one is the
screen, where each bit lights a pixel.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Text"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    CharacterDisplay("CharacterDisplay")
    FlipFlopT("FlipFlopT (1)")
    And("And [#amp;]")
    FlipFlopT_2("FlipFlopT (2)")
    And_2("And [#amp;]")
    FlipFlopT_3("FlipFlopT (4)")
    And_3("And [#amp;]")
    FlipFlopT_4("FlipFlopT (8)")
    FlipFlopT e1@-->|"B1"| CharacterDisplay
    FlipFlopT_2 e2@-->|"B2"| CharacterDisplay
    FlipFlopT_3 e3@-->|"B4"| CharacterDisplay
    FlipFlopT_4 e4@-->|"B8"| CharacterDisplay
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

![The parts of Text in their places, with the wires between them](Text.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py --text "3.14159265358979"
```

It shows `HELLO WIREWORLD` over and over again. `--text` is another one, of 1 to 16 characters of ASCII. A shorter one ends with spaces. Two equal
letters side by side look like a long one, as in `HELLO`.

A letter takes 1536 generations, and for about half of them it stands still. Before that the display has to find it in its memory, and it
takes a while until the light has filled a pixel or left it.

In Golly you can see how the wires get to the pixels without crossing. The outer ones come from the sides, the lowest pixel from the farthest
wire. The pixels in the middle are surrounded, so their wires go through the gaps between the others, two in each.

In [the sign](../sign) such displays stand side by side and show a whole word.

There is a second one with signals 4 generations apart, `period4.py`. The letters do not change any faster, as most of the time goes to the light, which
moves by one cell in a generation in both. The pixels are a little darker too. But there is a nice effect when Golly runs faster and shows only every 8th, 64th or 512th
generation. The light seems to stand still in `period4.py`, and it flickers in `circuit.py`. All these numbers are multiples of 4, so each electron
has moved just to the place of the next one, and the picture is the same. None of them is a multiple of 3, the distance between the electrons in `circuit.py`.

```bash
uv run wirematrix open period4.py
```

The comments in `circuit.py` explain how it is built, and the ones of `Pixel`, `PixelDisplay` and `CharacterDisplay` in the library tell how the
display works.
