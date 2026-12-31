# Seven-segment display

A counter of 4 bits with a decoder, and a display of seven bars that shows each number as a digit, from 0 to 9 and then from A to F.

![The display counts from 1 to F and to 0](seven-segment.gif)

At the top there is the clock and the counter, with a T flip-flop for each bit. Below it a pulse goes from the left to the right
and waits in each stage that has a 1 above it: 1, 2, 4 or 8 steps. Then it goes back along seven loops of wire. Each of them holds
the table of one bar, 16 bits that go around, and the moment when the pulse comes decides which bit is taken. The flip-flop above
the loop keeps it, and the bar is lit until the next digit. The small ring below the loop doubles the number of electrons, so that the bar is
bright.

```bash
uv run wireworld run --open circuit.py
```

A tick takes 768 generations. The first digit is there about 450 generations after the start, and it is a 1, as the counter has counted
the first tick already. After 16 ticks everything begins anew.

To show other signs, change the table `LIT` in `circuit.py`. It says for each bar which digits light it. For example, a 7 with a
hook has the bar `F` too.

The comments in `circuit.py` explain how it is built, and the ones in `bar.py` tell about the bars. The thick bars
and the rings are borrowed from a countdown from 9 to 0. It is built around the ROM of
[the Wireworld computer](https://www.quinapalus.com/wi-index.html) by David Moore and Mark Owen, whose displays have such bars too.
