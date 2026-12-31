# Full adder

It adds two bits and the carry of a lower position, as we do on paper, digit by digit. It is made of two half adders, and an
`Or` for their carries, as there is never more than one.

Four of them in a row add numbers from 0 to 15. The carry goes through them one after another like a wave, so this is called
a ripple-carry adder.

`circuit.py` has:

- `HalfAdder`, an element of this project. It is made of elements of the library with `Composite`, and used like a
  gate. It has two shapes, for signals 5 or more generations apart, and one with a clock inside, for
  signals each 4 generations.
- `FullAdder` takes signals 5 or more generations apart.
- `ClockedFullAdder` has `period=4`, so the shape of `HalfAdder` with a clock is chosen. It is larger and takes longer
  to answer, but it works together with `Nand`, `Nor` and `Not`, which have the same clock.

`four_bits.py` makes `FullAdder` an element in the same way, and joins four of them: the carry of each one goes to
the next. `Adder` and `ClockedAdder` add two numbers from 0 to 15. The bits of the result do not leave together: a
higher one waits for the carry of the lower ones, so it comes later.

```bash
uv run wireworld run circuit.py
uv run wireworld run circuit.py FullAdder
uv run wireworld run --open circuit.py -a 1 -b 0 --carry-in 1 ClockedFullAdder
uv run wireworld run --open four_bits.py -a 6 -b 7 Adder
uv run wireworld check circuit.py
uv run wireworld export circuit.py --format png
```

The rings on the wires of inputs and outputs are lamps: an electron stays in each one that a signal has passed, so
Golly shows both numbers and the result when all the other electrons are gone.

`run` prints the results, taken from the simulation. With names of circuits after the script, only these are made.
`-a`, `-b` and, in `circuit.py`, `--carry-in` are the numbers to add. Without them `run` prints a table, and in Golly the circuits of
`circuit.py` start with 1 + 1 + 1, and the ones of `four_bits.py` with 15 + 1, where the carry goes through all the bits.

`check` of `four_bits.py` takes a while, mostly for `ClockedAdder` in the built-in simulator. `--engine bgolly` is faster.
