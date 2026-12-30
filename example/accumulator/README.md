# Accumulator

It keeps a number, adds 3 to it, and puts the sum in its place, again and again.

![The electrons in the loop of the result show 0, 3, 6, 9 and 12](accumulator.gif)

This is the heart of a simple computer: the first ones had a single register for all the calculations, and its name was the
accumulator.

The numbers go around in loops of wire, one bit after another. The result is in the loop in the middle. Each bit has two rows of
its own there, with an electron for a 1, and the lowest one is at the top. The number that is added is at the left, with the
lowest bit at the bottom. The adder between them is the one of [serial-adder](../serial-adder). The third loop, at the top,
says when to write.

```bash
uv run wireworld run circuit.py
uv run wireworld run --open circuit.py
```

`run` prints the results until they begin anew. There are only 4 bits, so 15 and 3 make 2:

```text
0 3 6 9 12 15 2 5 8 11 14 1 4 7 10 13 0
```

A round takes 540 generations. The bits of the result are in their places in the generations 216, 756, 1296 and so on. Between them
they go around, and the new ones replace the old ones.

To count in another way, change `STEP` in `circuit.py`. A `STEP` of 15 counts down, as 15 is the same as -1 here.

The comments in `circuit.py` explain how it is built.
