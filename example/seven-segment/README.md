# Seven-segment display

A counter of 4 bits, and a display of seven bars that shows each number as a digit, from 0 to 9 and then from A to F.

![The display counts from 1 to F and to 0](seven-segment.gif)

At the top there are the clock and the counter, with a T flip-flop for each bit. The wires go down from them to the display, which is
a single element of the library, `SevenSegment`. In its upper part a pulse goes from the left to the right and waits in each stage
that has a 1 above it: 1, 2, 4 or 8 steps. Then it goes back along seven loops of wire. Each of them holds the table of one bar, 16
bits that go around, and the moment when the pulse comes decides which bit is taken. The flip-flop above the loop keeps it, and the bar is
lit until the next digit. The small ring below the loop doubles the number of electrons, so that the bar is bright.

```bash
uv run wireworld run --open circuit.py
```

A tick takes 768 generations. The display starts with a 0, and the 1 is complete about 940 generations after the start. After 16 ticks
everything begins anew.

The comments in `circuit.py` explain how the counter is built, and the ones of `SevenSegmentDecoder` in the library tell about the
display. The thick bars and the rings are borrowed from a countdown from 9 to 0. It is built around the ROM of
[the Wireworld computer](https://www.quinapalus.com/wi-index.html) by David Moore and Mark Owen, whose displays have such bars too.
