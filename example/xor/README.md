# XOR

`XOR` is 1 when its inputs are different, as the light on a staircase with a switch at each end. It gives the last digit of
a sum, and it tells whether two bits differ. In WireWorld it is made of electrons that stop each other when they meet.

This is also a project to start from. Copy the directory, and set the path of `wireworld-sdk` in `pyproject.toml`.

- `circuit.py`: a XOR gate with wires, labels and lamps, which are the rings that stay lit after a signal. It simulates itself and writes `XorWires.mc`.
  `-a` and `-b` are its inputs, 1 and 0 without them.
- `xor_gate.py`: the gate alone, with a signal on one of its inputs. It prints the output from `logic()` and
  writes `Xor.mc`.

```bash
uv run python xor_gate.py
uv run wireworld run circuit.py
uv run wireworld run circuit.py -a 1 -b 1
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format mc
uv run wireworld export circuit.py --format png --generations 12
uv run wireworld export circuit.py --format text
```
