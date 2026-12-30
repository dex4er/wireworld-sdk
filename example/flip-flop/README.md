# Flip-flop

A memory of one bit. A signal on `S` (set) turns it on, and it stays on until a signal comes on `R` (reset). As long as
it is on, it sends one signal after another on `Q`. When both come together, `R` wins.

The memory is an electron that goes around in a loop. The comments in `circuit.py` tell how it gets there and how
it is stopped.

- `FlipFlopOf4` has a loop of 4 cells, for signals each 4 generations.
- `FlipFlopOf6` has a loop of 6 cells, for signals each 6 generations. It is smaller, and empty when it is off.

```bash
uv run wireworld run circuit.py
uv run wireworld run --open circuit.py FlipFlopOf6
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format png --generations 90
```

`run` prints what comes in and what comes out, one character for each period, and `#` is a signal:

```text
S ..#........##.....#.
R .......#.......#..#.
Q ..#####....####.....
```

All these signals are on the wires from the start, so in Golly they come to the flip-flop one after another. Run it
slowly and look at the loop. Then change `SIGNALS` in `circuit.py` and see what the flip-flop makes of it.
