# Basic gates

A gate takes one or two bits and answers with one. All of digital electronics, from a doorbell to a processor, is made of these few parts.
This is what each of them is for, and how it works in WireWorld.

| Gate     | Says                      | Symbol | 00  | 01  | 10  | 11  |
| -------- | ------------------------- | ------ | --- | --- | --- | --- |
| `And`    | both                      | `&`    | 0   | 0   | 0   | 1   |
| `Nand`   | not both                  | `&\`   | 1   | 1   | 1   | 0   |
| `Or`     | any of them               | `≥1`   | 0   | 1   | 1   | 1   |
| `Nor`    | neither                   | `≥1\`  | 1   | 0   | 0   | 0   |
| `Xor`    | only one, so they differ  | `=1`   | 0   | 1   | 1   | 0   |
| `Xnor`   | both or neither, so equal | `=1\`  | 1   | 0   | 0   | 1   |
| `Imply`  | if `A`, then `B`          |        | 1   | 1   | 0   | 1   |
| `Nimply` | `A` without `B`           |        | 0   | 0   | 1   | 0   |

The columns are `A` and `B`, so 10 is `A` alone. The ninth gate, `Not`, has one input only: 0 gives 1, and 1 gives 0. The symbols are the ones
of IEC 60617-12, where a backslash stands here for the small triangle or circle of a negated output.

The gates go in pairs, and the second one of a pair is always the first one with a `Not` behind it. The table is complete. Two bits have four
combinations, so there are 16 possible answers to them. Six of these need no gate for two bits, as they are always 0, always 1, or only `A`, `B` or one of
them negated. Two more are `Imply` and `Nimply` with their inputs changed.

To try them with numbers, take the filter of [example/cpu/bitwise](../../example/cpu/bitwise): `echo '12 10' | uv run python bitwise.py and`.

## In WireWorld

A signal is an electron on a wire. 1 is an electron that comes at its time, and 0 is none. Three things follow from it, and they shape all the gates:

- **Signals have to meet.** Both inputs have to come in the same generation, or a gate sees two single signals in place of a pair.
- **There is a shortest time between signals.** The cells of a gate need a few generations to get ready again. It is the _period_ in the list below: a gate with 5+
  takes signals 5 or more generations apart.
- **1 cannot come from nothing.** `Not`, `Nand`, `Nor`, `Xnor` and `Imply` answer 1 when no signal comes. So each of them has a clock, a loop of wire with an
  electron that goes around, and sends a signal in each round unless it is stopped. Such a gate works only in the rhythm of its
  clock, every 4 or 6 generations. In electronics it is the other way round: there a gate with a negated output is often the cheaper one.

Most of the gates use one trick, a bar of three cells. A cell lights up when one or two of its neighbours are heads of electrons, and stays dark when there
are three or more. A signal that lights only a part of the bar goes on behind it. When a second one lights the rest at the same moment, the way is
closed. A signal that comes from a side into the middle of a bar lights all of it, and so it cannot get into another wire that meets the bar in the middle.

In the pictures each gate is there once for each combination of its inputs, 00, 01, 10 and 11 from the left to the right. `A` is above or at the left, `B` below, and
the answer is at the right. A signal comes every 6 generations on each wire with a 1. Light yellow is the head of an electron, and blue its tail.

## Not

![Without a signal the electrons of the loop get out, and with one they do not](not.gif)

It turns "there is" into "there is not". `And` and `Or` can never do that, so it is what makes a set of gates complete: with `And` and `Not` any logic can be
built.

The electron in the loop sends a signal to the output in each round. A signal on `A` meets it at the bar and stops it, but the electron in the loop itself goes on.

## And

![Only two signals at once get through](and.gif)

It asks for two conditions at once: the key is in the lock, and the brake is pressed. It is also a gate in the literal sense, as `B` passes only while `A`
is there.

A cell cannot tell two electrons from one, so they do not add up to anything. All that is easy is to stop one with another, and `And` is made of
a stop that is itself stopped. `B` goes two ways, and the short one leads to a bar where it closes the long one, so `B` alone never gets out. `A` runs
through the short way a moment earlier. The cells behind it are not ready yet, the stop does not come, and `B` gets through.

For signals 3 or 4 generations apart it is made of two `Nimply`: `B` and not "`B` and not `A`". There is also one for a rhythm of exactly 4, where a `Not` makes the
stop from `A`.

## Nand

![Two signals at once stop both loops](nand.gif)

It is enough for everything: any other gate, and any computer, can be made of `Nand` alone, as [an example shows](../../example/basic/universal). In a chip it is also cheaper
than `And`.

"Not both" is the same as "not `A`, or not `B`". So there are two loops, one for each input, and their outputs meet in the middle. It is silent only when both of
them are stopped.

## Or

![A signal from any side goes on, but not to the other side](or.gif)

It joins two wires into one: a doorbell with two buttons, or an alarm with many sensors.

It is a single bar, and the smallest gate of all. Two wires could simply touch, but then a signal from `A` would run back along the wire of `B` as well.
The bar lets it out only at its end. Two signals at once light the same bar, and give one signal.

## Nor

![Any signal stops the loop](nor.gif)

It is enough for everything too. The Apollo Guidance Computer, which took people to the Moon, was built of `Nor` gates only. A [full adder](../../example/basic/full-adder) can
be made of nine.

`A` and `B` are joined in a bar as in `Or`, and any of them stops the loop of a `Not`. One loop is enough, so it is smaller than `Nand`.

## Xor

![Two signals at once stop each other](xor.gif)

It tells whether two bits differ, as the light on a staircase with a switch at each end. It is also the last digit of a sum, as 1 + 1 is 10, so it is in
every adder. And it negates on demand: `A` xor 1 is not `A`.

In electronics it takes several other gates. In WireWorld it is one of the smallest, as electrons that meet stop each other. Between the inputs and the output there
are three cells in a column. One signal lights two of them and goes on, and two signals light all three.

For signals 3 generations apart there is a larger shape, made of two `Nimply`: "only `A`" at the bottom, "only `B`" at the top. In between is the one for 4. There
each signal sends a copy of itself to the other side, which stops what would come back.

## Xnor

![Equal inputs let the electrons of the loop out](xnor.gif)

It compares: two numbers are equal when `Xnor` says so for each pair of their bits. A code lock is made of it, and a memory that waits for its address.

It is `Xor` with a `Not` right behind it, so close that there is a single cell between them. What gets through the `Xor` stops the loop.

## Imply

![Only A alone stops the signal](imply.gif)

It checks a rule. "When the machine runs, the door is closed" is broken in one case only, when the machine runs and the door is not closed. While it stands, the
rule holds, whatever the door does.

"If `A`, then `B`" is the same as "not `A`, or `B`". So it is a `Nand` with a plain wire in the place of the second loop: a signal goes out when `A` does not stop the loop, or when
`B` comes.

## Nimply

![A gets through only without B](nimply.gif)

`B` is a stop for `A`: an alarm that can be switched off, or a machine that does not start while its door is open. For two bits as numbers it tells that `A` is greater than
`B`. It is also called AND-NOT, or the inhibit gate.

This is the trick with the bar alone, and it is hidden in most of the other gates. `A` goes down to one cell above the middle of the bar, and up again to the output. `B`
lights the whole bar a moment before, and next to three heads that cell stays dark.

## Shapes

A gate may have several shapes with the same logic. The framework takes the first one that works with the signals of a circuit. The delay is the time from the input to the
output, and the size is in cells.

```text
gate    period  clock  delay     size  cells
Not          4    yes      5    6 x 8     14
Not          6    yes      6    7 x 8     16
Not          6    yes      4   7 x 10     17
And         5+     no     10    9 x 9     23
And         3+     no     20  19 x 12     62
And          4    yes     13  15 x 10     40
Nand         4    yes      5   6 x 13     27
Nand         6    yes      6   7 x 17     32
Or          3+     no      2    5 x 3      6
Nor          4    yes      7    8 x 8     20
Nor          6    yes      9   10 x 9     23
Xor         5+     no      4    7 x 5     14
Xor         4+     no      9  10 x 11     34
Xor         3+     no     15  11 x 15     54
Xor          4    yes      4   7 x 10     21
Xnor         4    yes     14  15 x 11     47
Xnor         6    yes     11  12 x 10     32
Xnor         4    yes      9   8 x 15     34
Imply        4    yes      5   6 x 10     19
Imply        6    yes      6   7 x 12     23
Nimply      5+     no      4    5 x 5      9
Nimply      3+     no      9   10 x 9     25
Nimply       4    yes      6   10 x 8     22
```

Two things are worth noticing. A shape that is faster in taking signals, for 4 generations in place of 6, may be slower in answering, as the ones of `And` and
`Xor` without a clock are. And 4 is not always the better choice for a circuit: when all of it works with 6, the small shapes of `Xor`, `And` and of the crossing can be used.

How the shapes are built, cell by cell, is told in the comments of [gates.py](../../src/wirematrix/library/basic/gates.py) and, for `And`, of
[its own file](../../src/wirematrix/library/composite/gates.py). To see one in Golly or to check it:

```bash
uv run wirematrix export Xor --format rle
uv run wirematrix check Xor
```
