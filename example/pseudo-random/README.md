# Pseudo-random numbers

A generator of numbers that look random. It has a clock inside and no input: it goes through the numbers from 0 to 14 in a
mixed order, shows them on 4 lamps, and starts anew.

![The lamps show 7, then 11, and then 13, while two bits go back over the top](pseudo-random.gif)

A circuit cannot throw a die, but it can go through its states in an order that looks as if there was none. Games use it,
synthesizers make noise of it, and GPS satellites are told apart by such codes. It is not good for secrets, as a few bits are
enough to calculate all the others.

It is a linear feedback shift register. Four D flip-flops stand in a row, and with each tick of the clock all the bits move
by one place to the right. The last two go back over the top through an `Xor` and a `Not`, and make the new first bit: it is 1
when they are the same.

| Tick | 8   | 4   | 2   | 1   | Number |
| ---- | --- | --- | --- | --- | ------ |
| 3    | ●   | ●   | ●   |     | 14     |
| 4    |     | ●   | ●   | ●   | 7      |
| 5    | ●   |     | ●   | ●   | 11     |
| 6    | ●   | ●   |     | ●   | 13     |

```bash
uv run wireworld run circuit.py
uv run wireworld run --open circuit.py
```

`run` prints all the numbers:

```text
tick  3  # # # .  14
tick  4  . # # #   7
tick  5  # . # #  11
tick  6  # # . #  13
```

The only number that never comes is 15. All ones would give one more 1, so the circuit would stay there for ever.

In Golly a tick takes 264 generations, and the whole round 3960. Look at the wires over the top: they carry the two bits that
decide about the next number, long before the tick comes. The last bit also leaves the circuit on `Q`, as a stream of random
bits. The comments in `circuit.py` explain how it is built.
