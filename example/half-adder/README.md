# Half adder

It adds two bits: `Sum` is `A` xor `B`, and `Carry` is `A` and `B`. Both gates need both inputs, so two wires
have to cross, which is what `Cross` is for.

`circuit.py` has it twice, made by the same function:

- `HalfAdder` takes signals 5 or more generations apart.
- `FastHalfAdder` has `period=4`, so other shapes of the same elements are chosen. It is larger and takes
  longer to answer, but it works together with `Nand`, `Nor` and `Not`.

```bash
uv run wireworld run circuit.py
uv run wireworld run --open --name HalfAdder circuit.py
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format png
```

`run` prints the results, taken from the simulation. In Golly, both start with 1 + 1.
