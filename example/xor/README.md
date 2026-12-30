# XOR

A project to start from. Copy the directory, and set the path of `wireworld-sdk` in `pyproject.toml`.

- `circuit.py`: a XOR gate with wires, labels and lamps, which are the rings that stay lit after a signal. It simulates itself and writes `XorWires.mc`.
- `xor_gate.py`: the gate alone, with a signal on one of its inputs. It prints the output from `logic()` and
  writes `Xor.mc`.

```bash
uv run python xor_gate.py
uv run wireworld run circuit.py
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format mc
uv run wireworld export circuit.py --format png --generations 12
uv run wireworld export circuit.py --format text
```
