# Message

A word on a seven-segment display, one letter after another.

![The display spells DEADC0DE](message.gif)

At the top a clock moves a counter of 3 bits. Its number is the address for the memory below, a `Rom` of the library with 8 words of 4 bits, and
each word is a letter. The [display](../seven-segment) gets these 4 bits and makes a letter of them.

```bash
uv run wireworld run --open circuit.py
uv run wireworld run --open circuit.py --text C0FFEE
```

It spells `DEADC0DE` over and over again. `--text` is another word, of 1 to 8 digits from `0` to `F`. When it is shorter than 8, its last
letter stays until the word begins anew. Two equal letters side by side look like a long one, as in `C0FFEE`.

A letter takes 768 generations. The display starts with a 0, and the first letter is complete about 780 generations after the start. Until
then a wrong one may flash for a moment, as the first bits come to the display just when it looks for them. The first letter is
shorter than the others, and from the second one on each has its full time.

In Golly you can see the word itself. The four loops in the middle, under the counter, hold the letters, one bit of each of them in a loop. The
seven loops below them hold the tables of the bars.

The comments in `circuit.py` explain how it is built, and the ones of `Rom` in the library tell how an address finds its word.
