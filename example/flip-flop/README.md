# Flip-flop

An RS flip-flop is the simplest memory: it keeps one bit. A gate forgets its result as soon as its inputs are gone,
while a flip-flop stays on or off until someone changes it.

| `S` | `R` | `Q`                  |
| --- | --- | -------------------- |
|     |     | as it was            |
| 1   |     | 1, `S` is for set    |
|     | 1   | 0, `R` is for reset  |
| 1   | 1   | 0, as the reset wins |

It is good for noting that something has happened, such as an alarm or a request. It is also what registers and the
memory of a computer are built from.

What it remembers is an electron in a loop. `S` puts it in, `R` takes it out, and as long as it goes around, one
signal after another comes out on `Q`.

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py -s '.#....#' -r '....#'
uv run wireworld run --open circuit.py FlipFlopOf6
```

`run` prints what comes in and what comes out, and `#` is a signal:

```text
S ..#........##.....#.
R .......#.......#..#.
Q ..#####....####.....
```

In Golly these signals come to the flip-flop one after another. Run it slowly and look at the loop. Then give
it other signals with `-s` and `-r`, and see what the flip-flop makes of them.

There are two of them. `FlipFlopOf6` has a loop of 6 cells, so it works in a rhythm of 6 generations. `FlipFlopOf4` is
faster, but it needs a second loop to be ready for `R` in time, so it is larger. The comments in `circuit.py` explain how
both are built.
