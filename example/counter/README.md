# Counter

A counter of 8 bits with a clock inside. It has no input: it counts from 0 to 255 by itself, shows the number on 8 lamps, and
starts anew.

![The step from 127 to 128, and to 129](counter.gif)

Counters are everywhere. A processor has one to know which instruction is next, a watch counts the vibrations of its crystal
to get seconds, and a display counts rows and dots. As each bit changes half as often as the one before it, a counter also
divides the frequency of a clock.

Each bit is a T flip-flop, a memory that changes to the other state with each signal, and an `And` that makes the carry. The
lowest bit changes with each tick of the clock. The others change when all the bits below them were 1:

| Tick | 128 | 64  | 32  | 16  | 8   | 4   | 2   | 1   |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- |
| 126  |     | ●   | ●   | ●   | ●   | ●   | ●   |     |
| 127  |     | ●   | ●   | ●   | ●   | ●   | ●   | ●   |
| 128  | ●   |     |     |     |     |     |     |     |

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py 99 100 101
uv run wireworld run --open circuit.py
```

`run` prints the numbers for some ticks, or for the ones that you give after the script:

```text
tick   3  . . . . . . # #    3
tick   4  . . . . . # . .    4
tick 127  . # # # # # # #  127
tick 128  # . . . . . . .  128
```

In Golly, let it run and read the lamps as a number in the binary system, with the lowest digit at the right. A tick takes 264
generations, so make it faster to see the higher digits change. All the 256 numbers take 67584 generations.

Then stop it at the generation 33500, when the lamps show 127, and run it slowly. The carry goes from the right to the left
like a wave, and the lamps change one after another. This is what limits the speed of such a counter, and the clock is just
slow enough for the last lamp. The comments in `circuit.py` explain how it is built.
