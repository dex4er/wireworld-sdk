# Adding machine

It adds a number to the sum again and again, and shows each sum as a digit, from 0 to 9 and then from A to F.

![The display counts from 1 to F and to 0](adding-machine.gif)

It is a small computer that knows a single instruction. At the top there is the [accumulator](../accumulator), where the sum goes around
in a loop of wire, one bit after another. Below it four flip-flops collect the bits and give them all at once to the
[display](../seven-segment).

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py --step 3
uv run wireworld run --open circuit.py --step 3
```

`--step` is the number to add, 1 without it. `run` prints what the display shows. There are only 4 bits, so F and 3 make 2:

```text
0 3 6 9 C F 2 5 8 B E 1 4 7 A D 0
```

With `--step -1` it counts down.

A new digit comes every 768 generations. The first one after the 0 is complete about 1800 generations after the start.

In Golly, stop it when the four electrons in the large loop at the right get to its exit, and run it slowly. They are the signal to write the
new sum. The same signal goes to the flip-flops too, and there the bits of the old one move from the right to the left.

The comments in `circuit.py` explain how it is built.
