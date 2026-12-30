# KITT 2000

The scanner of KITT, the car of Knight Rider: a light that runs there and back over 8 lamps, with a tail behind it.

![The light runs over the lamps from the left to the right and back](kitt.gif)

Such a circuit is known as a Larson scanner. The usual one has a counter that turns on one output after another, such as the
chip 4017, and diodes, as each lamp gets light from two outputs: on the way there, and on the way back.

| In electronics                    | Here                                         |
| --------------------------------- | -------------------------------------------- |
| the counter with a clock          | a loop of wire with electrons that go around |
| two diodes at a lamp              | an `Or` gate                                 |
| a bulb that needs time to go dark | a lamp whose rings go out one after another  |

```bash
uv run wireworld run circuit.py
uv run wireworld run --open circuit.py
```

`run` prints which lamp gets light in which generation:

```text
120  . . . . # . . .
150  . . . . . # . .
180  . . . . . . # .
258  . . . . . . . #
336  . . . . . . # .
366  . . . . . # . .
```

In Golly, make it fast enough. A whole round takes 546 generations, and the light looks right when it takes one or two
seconds. The comments in `circuit.py` explain how it is built, and `loop.py` has the counter.
