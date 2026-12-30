# Dice

An electronic die. It rolls by itself, stops from time to time, and shows its number with seven lamps.

![The die rolls from 2 over 6 and 4 to 5](dice.gif)

A clock ticks, and a generator of pseudo-random bits, the one of [pseudo-random](../pseudo-random), decides at each tick
whether the die rolls over to the next face. So it lies for a few ticks, rolls, hesitates, and rolls again.

The die is a Johnson counter: three D flip-flops in a loop with a `Not`, which go through six states. The dots of a die go in
pairs, so four signals are enough for the lamps:

| Face | Middle | One diagonal | The other one | Sides |
| ---- | ------ | ------------ | ------------- | ----- |
| 2    |        | ●            |               |       |
| 6    |        | ●            | ●             | ●     |
| 4    |        | ●            | ●             |       |
| 5    | ●      | ●            | ●             |       |
| 3    | ●      | ●            |               |       |
| 1    | ●      |              |               |       |

This is also the order in which it rolls. The opposite faces of a die add up to 7, and no two neighbours do that here, so a
real die could roll in the same way.

```bash
uv run wireworld run circuit.py
uv run wireworld run --open circuit.py
```

`run` prints the faces for 90 ticks, after which all begins anew. Each face comes 15 times, so the die is fair:

```text
2 2 2 2 2 6 4 5 5 3 1 1 1 2 2
6 6 6 6 6 4 5 3 3 1 2 2 2 6 6
4 4 4 4 4 5 3 1 1 2 6 6 6 4 4
```

It is not honest, though, as anyone can calculate what comes next. In Golly, let it run fast and stop it without looking: this
throw is yours. A tick takes 360 generations. When you stop in the middle of a roll, go on until all the lamps have changed.

The comments in `circuit.py` explain how it is built.
