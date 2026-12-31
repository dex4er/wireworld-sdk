# Serial adder

It adds two numbers in the same way as we do on paper: one digit after another, with the carry kept in mind.

![Two numbers go around in loops, and the lamps show one column of the addition after another](serial-adder.gif)

A single full adder is enough for numbers of any length. Their bits come one after another, the lowest one first, and a D
flip-flop keeps the carry until the next pair comes. The first computers worked like this, as each gate was a vacuum tube
then.

The numbers go around in the two loops at the left, for ever. The electrons stand in a column, one for each 1. In the upper
loop the lowest bit is at the bottom, in the lower one at the top, both next to the wire to the adder.

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py -a 7 -b 15
uv run wireworld run --open circuit.py -a 7 -b 15
```

`run` prints the whole addition:

```text
carry   1 1 1 0 0
A       0 1 0 1 1   11
B       0 1 1 1 0   14
S       1 1 0 0 1   25
```

The lamps show it column by column, from the right to the left. A lamp that is lit is a 1. A column takes 108 generations, and
after the fifth one the addition begins anew.

`-a` and `-b` are the numbers to add, from 0 to 15. The adder itself
takes numbers of any length, and only the loops would have to be longer.

The comments in `circuit.py` explain how it is built.
