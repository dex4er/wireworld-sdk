# Half adder

It adds two bits: `Sum` is `A` xor `B`, and `Carry` is `A` and `B`. Both gates need both inputs, so two wires
have to cross, which is what `Cross` is for.

`circuit.py` has it twice, made by the same function:

- `HalfAdder` takes signals 5 or more generations apart.
- `ClockedHalfAdder` has `period=4`, so other shapes of the same elements are chosen. The one of `And` has a
  clock inside, and signals have to keep its time. The circuit is larger and takes longer to answer, but it works together with
  `Nand`, `Nor` and `Not`, which have the same clock.

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py HalfAdder
uv run wireworld run --open circuit.py ClockedHalfAdder
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format png
```

The rings on the wires of inputs and outputs are lamps: an electron stays in each one that a signal has passed, so
Golly shows both numbers and the result when all the other electrons are gone.

`run` prints the results, taken from the simulation. With names of circuits after the script, only these are made. In Golly, both start with 1 + 1.
