# Full adder

It adds two bits and the carry of a lower position: two half adders, and an `Or` for their carries.

`circuit.py` has:

- `HalfAdder`, an element of this project. It is made of elements of the library with `Composite`, and used like a
  gate. It has two shapes, for signals 5 or more generations apart and for exactly 4.
- `FullAdder` takes signals 5 or more generations apart.
- `FastFullAdder` has `period=4`, so the other shape of `HalfAdder` is chosen. It is larger and takes longer to
  answer, but it works together with `Nand`, `Nor` and `Not`.

```bash
uv run wireworld run circuit.py
uv run wireworld run --open --name FullAdder circuit.py
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format png
```

`run` prints the results, taken from the simulation. In Golly, both start with 1 + 1 + 1.
