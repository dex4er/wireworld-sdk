# Half adder

It adds two bits: `Sum` is `A` xor `B`, and `Carry` is `A` and `B`. Both gates need both inputs, so two wires
have to cross, which is what `Cross` is for.

| `A` | `B` | `Carry` | `Sum` |
| --- | --- | ------- | ----- |
| 0   | 0   | 0       | 0     |
| 0   | 1   | 0       | 1     |
| 1   | 0   | 0       | 1     |
| 1   | 1   | 1       | 0     |

This is where logic becomes arithmetic. It is only a half, as it has no place for a carry from the digit before: two of
them make a [full adder](../full-adder).

`circuit.py` has it twice, made by the same function:

- `HalfAdder` takes signals 5 or more generations apart.
- `ClockedHalfAdder` takes them every 4 generations, in the rhythm of `Nand`, `Nor` and `Not`. More sums come in the same
  time, but the circuit is larger, and each of them takes longer.

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py HalfAdder
uv run wireworld run --open circuit.py -a 1 -b 0 ClockedHalfAdder
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format png
```

The rings on the wires of inputs and outputs are lamps: an electron stays in each one that a signal has passed, so
Golly shows both numbers and the result when all the other electrons are gone.

`run` prints the results, taken from the simulation. With names of circuits after the script, only these are made. `-a` and `-b`
are the bits to add, and without them it prints the whole table. In Golly, both start with 1 + 1 then.
