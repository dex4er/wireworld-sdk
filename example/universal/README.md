# All gates of NAND and NOR

`NAND` alone is enough to make any other gate, and so is `NOR`. So a whole computer can be built of one kind of
part, as the Apollo Guidance Computer was of `NOR`. The price is time: each gate on the way adds its own delay.

- `nand.py`: `NOT`, `AND`, `OR`, `NOR`, `XOR` and `XNOR` made of `Nand`.
- `nor.py`: `NOT`, `OR`, `AND`, `NAND`, `XNOR` and `XOR` made of `Nor`.
- `mixed.py`: `AND` and `OR` made of one gate of each kind.
- `gates.py`: what they share. A gate is a function there, which takes signals and returns a signal, so
  others are made as in `not_(nand(a, b))`.

```bash
uv run wireworld run nand.py
uv run wireworld run --open nand.py NandXor
uv run wireworld check nand.py nor.py mixed.py
uv run wireworld export nand.py --format mc
uv run wireworld export nand.py --format png
```

`run` prints the tables of truth, taken from the simulation, of all the gates or of the ones named after the script:

```text
NandXor  gates: 4   00 -> 0,  01 -> 1,  10 -> 1,  11 -> 0
```

The rings on the wires of inputs are lamps, which stay lit after a signal. There is none on the output: the gates
send signals without any inputs too, so it would always be lit.

The gates work in the generations 0, 4, 8 and so on, and the first right value comes to `Y` after the delay
that `run` prints. What comes before it is from the wires that were empty at the start.
