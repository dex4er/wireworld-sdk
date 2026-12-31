# Register

A register of 4 bits. A flip-flop keeps one bit, and a row of them with a common clock keeps a number. A processor has
its registers for all that it works on right now: the numbers to add, the result, the place in the program.

![Digits run along the wires, and the lamps show the ones that the register keeps: 5, 8 and 0](register.gif)

| Wires     |                                                                             |
| --------- | --------------------------------------------------------------------------- |
| `D3`…`D0` | the data, a number that may be a different one each time                    |
| `C`       | the clock, whose signal tells the register to take the number that is there |
| `Q3`…`Q0` | the number that it keeps, until the next signal of the clock                |

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py --data 2718281828 --clock '..#...#'
uv run wireworld run --open circuit.py
```

`run` prints the numbers that come, the signals of the clock, and what the register has:

```text
D 314159265358979323846264338327950288
C ....#.............#.............#...
Q 000005555555555555588888888888888000
```

The digits of pi come one after another, and it takes only three of them. In Golly they wait on the wires at the left, and
the lamps at the right show 5 = 4 + 1, then 8, and go out with the 0 at the end. `--data` gives it
other digits, and `--clock` tells when it takes them.

The flip-flops stand on stairs, as the clock gets to each next one later. The comments in `circuit.py` explain why, and what
the round things before them are for.
