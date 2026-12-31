# Accumulator

It keeps a number, adds another one to it, here 3, and puts the sum in its place, again and again.

![The electrons in the loop of the result show 0, 3, 6, 9 and so on](accumulator.gif)

This is the heart of a simple computer: the first ones had a single register for all the calculations, and its name was the
accumulator.

The numbers go around in loops of wire, one bit after another, with an electron for a 1. The result is in the loop in the middle,
the number that is added is at the left, and the adder is above them. The third loop, at the right, says when to write.

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py --step 5
uv run wireworld run --open circuit.py --step 1000 --bits 15
```

`run` prints the results until they begin anew. There are only 4 bits, so 15 and 3 make 2:

```text
0 3 6 9 12 15 2 5 8 11 14 1 4 7 10 13 0
```

A round takes 96 generations. In the generations 60, 156, 252 and so on the result can be read in the loop: it is in the second row
from the top, as a binary number, with an electron for each 1 and 6 cells for each bit. The animation stops there for a moment. Between
these moments the bits go around, and the new ones replace the old ones.

`--step` is the number to add. With `--step -1` it counts down, as -1 is the same as 15 here. With more `--bits`, up to 15, it counts
further, and `run` prints the first 17 results.

The comments in `circuit.py` explain how it is built.
