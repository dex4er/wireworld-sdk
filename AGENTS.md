# AGENTS.md

How the project works and why. Usage is in [README.md](README.md).

The project is WireMatrix, and its distribution, the package to import and the command are `wirematrix`. WireWorld is the cellular automaton
that its patterns are for, so this name stays where the cells are meant: `rule = WireWorld` in the patterns, the engine `wireworld`, which runs them
without Golly, and the format `verilog-wireworld`, whose files end with `.wireworld.v`.

## Modules

- `grid.py`: sparse `Grid` with the simulator, and `Layout`, which places elements and enforces `+`.
- `element.py`: the definition of an element: `Input`, `Output`, `Shape`, and the `Variant` made of them, with its
  8 orientations.
- `entity.py`: an object of the class of an element, with its signals and its shapes.
- `wire.py`: `Wire`, an element that makes its shape from a path, and `route`, which finds the path.
- `placement.py`: places for the elements and the pins without `at`.
- `circuit.py`: `Circuit`, which joins placed elements with wires and compiles them to an element.
- `font.py`: the 3x5 letters of labels, drawn as text in the file.
- `library/`: the elements that come with the framework, exported by its `__init__.py`. The ones in `basic`
  have cells of their own: gates with diagrams in `gates.py`, both lamps in `lamp.py`, and those that make their cells
  from parameters in modules of their own. The ones in `composite` are made of others, in all of their shapes or in some, so
  `composite` imports `basic` and never the other way.
- `simulation.py`: `Simulation`, the model of a circuit in motion, without cells.
- `render.py`: files of elements and circuits, `image.py`: PNG and GIF, without a library for them, and `colours.py`: the colours there and in Golly.
- `info.py`: the numbers of `wirematrix info`: sizes, neighbours of the cells, the distance of signals, ticks, elements and wires.
- `mermaid.py`: circuits as flowcharts of Mermaid, from their connections alone.
- `svg.py`: circuits as drawings in SVG, with the elements in their places and the ways of the wires.
- `verilog.py`: shapes as chips in Verilog, cell by cell, and `verilog_model.py`: circuits as chips made of their elements.
- `hardware.py`: what an element says about itself for the latter.
- `project.py`: loads the scripts of a project, with elements and circuits.
- `golly.py`: RLE, the calls of `bgolly`, and Golly that goes on with a pattern, without a window or, with `window.lua`, in one.
- `stream.py`: `Stream`, signals that come to a circuit while it works, for `wirematrix run`.
- `serial_port.py`: `SerialPort`, bytes that go through a circuit and come back, on top of a `Stream`.
- `view.py`: what lamps and displays show, as text for `wirematrix run --show`.
- `words.py`: `Words`, numbers for the slots of a `Stream` and back, side by side on several wires or bit after bit on one.
- `verify.py`: the test bench: `verify` against `logic()`, `probe` to measure an unknown element.
- `cli.py`: `wirematrix run | open | check | info | export | import`.

Commands: `uv run pyjo-prove -r -j 4 t`, `uv run wirematrix check Xor`.
Subtests that need `bgolly`, `lua` or `iverilog` are skipped without it, so look for skips before you call a change verified.

Tests are TAP scripts in `t`, written with `Pyjo.Test` of
[Pyjoyment](https://github.com/pyjoyment/Pyjoyment). They find
the files of the repository from their own place, so they run from any directory.

The examples are in groups: `basic` without a memory, `sequential` with one, `cpu` for the parts of a processor, `device` for whole things with lamps or a display, and `network` for data that come from outside. Each one belongs to the group of what it is for,
and not of what it is made of: nearly all the devices have counters. `example/README.md` lists them in an order to read them in, and `t/readme.py` fails when one is missing there. The main `README.md` mentions only those that explain something in it.

`example/basic/xor` is a project to start from, with a `pyproject.toml` of its own that takes the framework
from this repository. The tests run its files.
`example/basic/universal` makes all the gates of `Nand` and of `Nor`. None of them needs wires that cross.
`example/basic/half-adder` does, and it shows one function that makes a small circuit and a faster one, by `period`.
`example/basic/full-adder` has the half adder as a `Composite` with a shape for each period, in place of a nested
`Circuit`, so the full adder chooses the shape and `period` is given only once. Its `four_bits.py` does the same with
the full adder. The order of the pins there keeps wires from crossing: a carry leaves at the bottom of an adder and
comes in at the top of the next one.
Its `nor.py` has nested circuits in place of a `Composite`, so that the flowchart shows all the nine gates. Such an adder cannot be drawn
flat, and with a single crossing neither. One in each block of four gates is enough, across the wire of the gate that knows "only A".
`compare.py` leaves out the letters, as the two adders have different labels, and `t/examples.py` compares its output with the README.
Its `calculator.py` has no circuit in a variable, only a `Stream` of `four_bits.py` without lamps, so `check` has nothing to do there. `t/examples.py` compares the numbers of cells and generations in
the README with it.
Its `lookahead.py` looks ahead over pairs only. The full formulas for the carries of 4 digits took about 50 crossings in the best drawing that a search found, and a pair takes 7.
The order of the pins of `LookAhead` and `PairSums` keeps the wires between them from crossing, and the framework finds all the places itself. The adder is split into a part
before the carry and one after it, as an element takes all its inputs at the same time. The carry crosses `P0`, `G0` and `P1` before the sums and not the wires of `S0` and `S1` after
them: both signals of a `Cross` have to meet, so there it would wait for the sums. `Ripple` is split in the same way, to compare only the carries. `t/lookahead.py` compares
the output of `compare_carry.py` with the README.
`example/sequential/flip-flop` has pins far from the element, so that a row of signals fits on the wires: a wire of `n` cells holds
what comes in the next `n` generations.
`example/sequential/counter` chooses the variants of 6 itself, as `Circuit._choose` takes the smallest period: all of them work with the
clock of 264, so it would take the ones of 4, with a large `And`. `period=6` is not possible, as the clock does not keep it. The
clock is longer than the way of the carry through all the bits, 36 generations for each, so a change of `STEP` or of the lamps
may need a longer one. All its outputs face down, so they have to be below the loop of the clock.
Its `counter.gif`, which the main `README.md` shows as well, can be made again with `wirematrix export example/sequential/counter/circuit.py --format gif
--leads 0 -g 33504 --until 34054 --step 2`. Do it when the circuit changes. With signals 6 apart, a larger step
looks as if they went backwards.
`example/sequential/pseudo-random` has two feedback loops. Its `Xor` and `Not` stand at the start of the register, as what leaves them
has to come in time with the tick, while the wires to them may be late by any number of periods. With them at the other end
the first bit gets its tick about 100 generations later, and the lamps show wrong numbers for most of the time. The clock is
in the middle for the same reason, and the test checks how long each number is on the lamps. Its name is not `random`, as
`t/random.py` would hide the module of Python from all the tests. Its `pseudo-random.gif` is made with `--leads 0 -g 1000
--until 1528 --step 2 --scale 3`.
`example/device/dice` is made of nested circuits, as each of them could be placed on its own then. `at` of a nested circuit is the corner of
its shape, so a change of its inside may move it. The order of the bits in `die` and of the pins between it and the lamps is
what keeps the crossings at two. The faces of the counter are chosen so that each gate needs only neighbouring bits, and
opposite faces never follow each other. The number of ones in a round of the random bits, 7, has no common divisor with 6, or
some faces would never rest. Its `dice.gif` is made with `--leads 0 -g 1500 --until 2940 --step 14 --scale 3`: signals 6
apart seem to go forward by 2 cells with such a step.
`example/device/kitt` has an element of its own in `loop.py`, a clock with an output at many places, so that `circuit.py` has only the
circuit. Its electrons are 6 apart, and all the exits a multiple of 6 from the start, so its `logic()` counts periods. Both
signals of a gate have to meet for the framework, so the `delay` of the outputs at the bottom is larger by the difference of
the two wires. All the lamps are inside of the loop, so the circuit has no output, and `check` has nothing to
compare: only `t/kitt.py`, which looks at the lamps, finds a mistake. With more than 6 electrons the lamps beside the ends may
not go dark between the way there and the way back. Its `kitt.gif` goes around without a jump, as it has a whole round of 546
generations: `--leads 0 -g 1092 --until 1624 --step 14 --scale 3`.
An animation that goes into the repository is made with `export` and then packed with ImageMagick, `magick build/Counter.gif
-coalesce -layers optimize example/sequential/counter/counter.gif`. The pixels stay the same, and the file gets smaller, as it can go back to an
earlier picture, which `to_gif` does not do.
`example/sequential/serial-adder` has a loop of exactly one `TICK`, so any change of the places in `serial_adder` or `half_adder` that makes it
longer is a `TimingError` of the clock. The places were found by trying many at random, with the smallest `Circuit.loop`: with
the half adder of `example/basic/full-adder`, which is placed for looks, it is above 250. `Carry` leaves behind the gate and not
from the flip-flop, as the wire of the clock encloses that one. A, B and the clock have to come to the adder together, and the
router has little room there, so the clock stands right above its input. The numbers of `tap` make the lamps light
together, which the test checks, and depend on the wires to them. With more `BITS` the loops get higher, so they and the lamps
need other places. Its `serial-adder.gif` has two rounds and goes around without a jump: `--leads 0 -g 1080 --until 2152 --step 8
--scale 3`.
It stays with the full adder on purpose, to show such a loop. `SerialAdder` of the library is the one to use in circuits.
`example/cpu/comparator` has all the three loops in time without any number to measure, as `BitSequence` and `Clock` start together, and the framework makes the wires equal for the signals that
start together. The wire of the clock to the flip-flops needs room for loops. The places were found by trying many at random. Its `comparator.gif` is a whole round of 4 guesses, from the
answer to the first one: `--leads 0 -g 1200 --until 1956 --step 7 --scale 3`.
Its `one_bit.py` is the comparator of the textbooks gate by gate, which cannot be drawn flat, whatever the order of the pins. Its `four_bits.py` is the same comparison as in `SerialComparator`, with a
link for each bit in place of a flip-flop. A link can be drawn flat, but then `Greater` leaves between the inputs, so a row of links needs the one crossing. The places of the first link and of the `Nor` fit
chains of 2, 3 and 4 bits, which `compare.py` makes, without lamps. They were found by trying many at random, for all the three together. The loops for the higher bits need the free rows between the
pins and the links, and with 5 bits there is not enough room. `t/comparator.py` checks the cells of the chain in `bgolly` only, and `t/examples.py` compares the output of `compare.py` with the README.
`example/basic/multiplexer` has no wires that cross, as `S` of the `Multiplexer` comes from the outside, next to `A`: the two at the left are mirrored to each other, with `S0` between them. This is why `D1`
is above `D0`. All its loops start together, so nothing is measured there. The lamp needs `MOMENT` of at least 4, or its rings do not go dark between two flashes. Its `multiplexer.gif` is a whole round of four
rhythms: `--leads 0 -g 1000 --until 1760 --step 8 --scale 3`. `textbook.py` and `gates` of `four_inputs.py` are the ones of the textbooks, and `t/examples.py` compares the output of `compare.py` with the README. The
places of all of them, and of `tree`, were found by trying many at random for the smallest area and delay, so that the comparison is fair. `gates` cannot be drawn flat, whatever the order of its pins.
`example/network/one-wire` has both ends of the wire as nested circuits, in `exchange.py`, so that each one has its counter beside its switches. In one flat circuit the framework would make the wires of
the far counter as long as the whole way of the data, which would be two more wires along the first one. The framework does not see that both counters have to be in step: `receiver(late)` is
turned by the signals between both switches, and `WAY` makes the wire as long as that needs, so only `t/one_wire.py` finds a mistake there. `far` has to stand so that the wire is straight, or it is longer than `WAY` says.
The places in both ends were found by trying many at random, for the smallest area. A dot of 2 turns gives two signals to each lamp of the receiver, wherever it begins, and a `Lamp(2)` stays lit between
signals 24 generations apart. `talk.py` keeps each bit for a whole turn for the same reason, so it does not have to know where the turn of the counter begins. It has no circuit in a variable.
Its `one-wire.gif` is a whole round of the letters: `--leads 0 -g 960 --until 1432 --step 8 --scale 3`.
`example/cpu/accumulator` works only when the way from `Tap` through the adder back to `D` makes a whole round of the loop, together with
`tap`: 60 + 36 = 96. The framework makes the wires equal within a period, so a layout with longer wires compiles as well, but its
bits come to other places and the results are wrong, which the test finds. Then take another turn of the loop for `tap`, or another place for
the adder: the places were found by trying many at random and counting the electrons in the loop. `write.Q` is made as late as the sum by
the router, which needs room for its folds. There is no number to start with: its lowest bit would have to leave the tap before the
generation 0. The number can be read in the second row of the loop in the generations from 59 to 63, and each round later.
Its `accumulator.gif` has 16 rounds and stops where the number can be read: `--leads 0 -g 1596 --until 3124 --step 8 --scale 6`, and then
`magick build/Accumulator.gif -coalesce -set delay '%[fx:t%12==0?100:5]' -layers optimize example/cpu/accumulator/accumulator.gif`.
`example/device/adding-machine` has the accumulator of `example/cpu/accumulator`, with the same places of its parts, as they make the way of a bit a
whole round. The loop of `write` is `ROUNDS` times as long. `FIRST` moves the number to other places of the loops, and so the change of the
display to another time of its round of 96: with 3 to 8 it is clean, and with the others a bar changes twice, which `t/adding_machine.py`
finds. It can be at most 11, or the number does not fit. The rest of the places were found by trying many at random. The output `Q` is
there for `run` and `check`, which would have nothing to look at without it. Its `adding-machine.gif` is a whole round of 16 results, from the
moment when the 3 is complete: `--leads 0 -g 1800 --until 14045 --step 31 --scale 2`.
`example/device/addition` has a phase that the framework does not see, as in `example/device/seven-segment`, and here for three displays: `LATE` is clean from 0 to 6, with the last digits of `t/addition.py`, where many bits change at
once. Below it the displays of `A` and `B` show wrong digits for a moment, and above it the one of the sum, as it is 2 periods later in its round of 96. With the sums of the example alone some of these mistakes do not
show. It has to be 4, as the numbers are at the start of their places in the loops. So another layout is brought back into the middle by the way to the first register: 6 cells more between `a`, `clock` and the displays are one
period more for all three. `APART` is a multiple of 96 for the same reason. The digits change one after another, which takes about 600 generations from the first to the last one, so `TICK` has to be much longer, or
there is hardly a moment in which all three belong together. It has to be a multiple of 96, and a multiple of a round of the loops with one number more. The output `S` is there for `run` and `check`. The elements of its `signs.py` have no
ports at all, so the framework cannot tell from a delay how long their light needs, and `turn` of their `Composite` gives it time. Its `addition.gif` is a whole
round of 11 sums: `--leads 0 -g 19452 --until 37359 --step 127 --scale 1`, and then `magick build/Addition.gif -coalesce -set delay 10 -layers optimize example/device/addition/addition.gif`.
`example/device/seven-segment` is a counter above `SevenSegment`. The display takes the number each 96 generations at a time of its own, which the
framework does not see, and `LATE` of the clock keeps the changes away from it: with 4 to 8 they are clean, and with 0 or 12 a bar
changes twice in a tick, which `t/seven_segment.py` finds. Other places of the elements may need another number. The bars have no output, so
`check` has nothing to compare. Its `seven-segment.gif` is a whole round of 16 ticks, from the moment when the 1 is complete:
`--leads 0 -g 13224 --until 25469 --step 31 --scale 2`. Signals are 6 apart in the wires and 3 apart in the bars, so only a step of one
more than a multiple of 6 shows both going forward.
`example/sequential/decade-counter` has no crossing, which depends on the order of the ports: the bit of 8 comes back to a `CrossAnd` and a `Nimply`, and not to a `Demultiplexer`, which does the same but has `Y` and `Z` the other
way round for the wires that go over the counter. The places were found by trying many at random, for a small difference between the delays of the bits, as the wires of the lower ones have to be as long as the one of
the highest. `LATE` is as in `example/device/seven-segment`: 0 to 6 and 14 to 15 are clean, and with the others a bar changes twice, which `t/decade_counter.py` finds. The cells repeat themselves after 20 digits and not 10, as the `FlipFlopT` in
the JK flip-flop turns over once in a round. Its `decade-counter.gif` has 10 of them, so a few electrons in that flip-flop jump at the end: `--leads 0 -g 8680 --until 16305 --step 61 --scale 2`, and then
`magick build/DecadeCounter.gif -coalesce -set delay 10 -layers optimize example/sequential/decade-counter/decade-counter.gif`.
Its `reset.py` has a `Counter` and the same phase: `LATE` is clean from 1 to 9, and stands in the middle. The number comes to the display about 170 generations later than in `circuit.py`, so the test looks at other moments of a tick. Its places were found by
trying many at random, with the gates connected before the display.
`example/device/digital-clock` has its counters as nested circuits in `counters.py`, each with the outputs at the distances of the inputs of a display, so that they stand right above it. A carry that leaves a counter has to cross the
bit that comes back to its gates. A `Cross` is a single element for the framework, so a carry that depends on the other wire there is a loop without a memory: the `Shift` of one period before it breaks the loop. The places in the counters were found by
trying many at random. The phase is the one of `example/device/seven-segment`, and here for four displays that change at different times: each one is clean in 9 of the 16 periods of a round, and not in the same ones. Both `Delay` on the carries bring
these windows together, and then `LATE` is clean from 322 to 330, which `t/digital_clock.py` finds with its four minutes. A wire that gets longer moves them, so look at the starts of the displays in `_equalize` modulo 96 and change `LATE` or a
`Delay` by the difference. A minute has to be a multiple of 96, half of it does not. It takes about 2400 generations until midnight is complete, so a minute of 2016 is too short. The cells repeat themselves after two days, as a JK flip-flop
may keep the same state in two ways. `bgolly` runs a whole day in about a second. The circuit has no output, so `check` has nothing to compare. Its `digital-clock.gif` has the first four minutes, with a jump at the end: `--leads 0 -g 1200 --until
17207 --step 121 --scale 1`, and then `magick build/DigitalClock.gif -coalesce -set delay 10 -layers optimize example/device/digital-clock/digital-clock.gif`.
Both clocks there are made of the same parts, a small library of the example: `counters.py`, `chain.py`, `face.py` and `setting.py`. The places in `add_sixty` and `add_crossing` are relative to the left display of a pair, so a pair fits anywhere with 192
between its displays. The module variables have a fixed time, for `check`, `export` and the tests, and only under `__main__` it is the one of the computer. After a change of the parts compare the cells of both clocks, as the order of the
connections matters.
Its `seconds.py` has a `WAIT` for each digit, so that all six change after the same look of the displays. Besides the phase, which is as above, these have to have the right number of whole rounds of 96, and the delays of the
framework do not tell it: look in the cells when the last signal of `B1` comes to each display at 19:59:59, and which bars change at once. `LATE` is clean from 143 to 151 there, and has to be below `HALF / STEP`. `GLOW` makes both colons light up
when the digits change. Its `seconds.gif` has 10 seconds, and plays at the real speed: `--leads 0 -g 110480 --until 129680 --step 193 --scale 1`, and then `magick build/SecondsClock.gif -coalesce -set delay 10 -layers optimize
example/device/digital-clock/seconds.gif`. It has no flowchart, as it is the same but for one more pair.
`example/device/inception` has loops that the framework cannot check, as `Shift` is `moving`: a way that is a period longer compiles as well, and only the heads are wrong then. Three things have to be true, and `t/inception.py`, which compares
all the starts of a row with a real wire, finds a mistake in each of them: within a cell the head comes back to its gate after one `ROUND` and the tail after two, the way to a neighbour and back takes two, and in a loop the ways in one
direction add up to one for each cell. A lone electron does not show the second one. To measure them, take `Circuit.starts` of both ends, the delay of the wire and the periods of the `Shift`.

- The places of a cell were found by trying many at random, first a cell alone, then three in a row, and then four in a loop, which is the same after half a turn, so that it closes by itself and only two places are free. A loop of two rows
  side by side has too long wires at its ends. In `row.py` an `APART` from 47 to 52 gives the same time in both directions.
- `put_head` and `put_tail` put signals on wires where they are in the same moment of the world inside: the tail has left its cell 54 generations before the head of the next one. Both have to come to a `Shift` at a multiple of 6. In the cells 2 and
  4 of the loop all of this is 24 generations later, and no wire there is long enough to begin with a head.
- A cell with three neighbours needs a `Cross`: in and out of each neighbour have to reach the gate at the top and the way out at the bottom, which can be drawn flat for two only. A third one fits only inside the wires of another one, and its way is about 100 generations too long then. A `Cross` is a single element for the framework, so the `Shift` before it breaks
  the loop through it, as in `example/device/digital-clock`. This `Shift` is fed by the gate and not by the one of the cell, or the way to the cell 3 would be 18 generations longer than the others, and then no start with heads at all the ends is possible.
- What comes through the `Cross` is late in its slot, so `_equalize` starts the gates of the cell 3 later and makes the wires back to them longer. Its delays are others for this reason (`late` and `tail` of `add_cell`): with the usual ones its head comes back
  after 90 generations. `starts` of a part that is fed by `Cross` is not the one of the others, so the way from cell to cell is the arrival at the gate and the difference between the `starts` of both `Shift` at the gates together. The simplest proof is the
  generation in which each lamp gets light: always a multiple of `ROUND` after the one of the start.
- The label `JUNCTION` has to stay at the left, as the router works within the bounds of what is placed: without these free columns the wires find no way around.
- `inverter.py` is put together from nested circuits, the tiles of `tiles.py`, as searching all the places at once is hopeless with 16 cells. Each tile was found alone, by trying many at random: the plain one first, the others from its left side and a sketch of the right
  one. The score was how short the ways through the tile are, as these limit `ROUND`. Its own loops have to take exactly one and two `ROUND`, which two pulses on an input show: the second one is lost only when it comes so much later.
- Between the tiles each way has a `Shift`. It cuts the loops, so the framework asks only for the right phase, and its periods make up for the distance. A way is from gate to gate: out of the tile, both wires, 6 for each period, and into the next tile.
  A tile may be later than others by any time. Then a way to it is longer by that and a way from it shorter, so only the sum around each loop is fixed: `ROUND` for each step. The slowest loop is from 4 to 5 and back, with exactly 102 and a `Shift` of a single period, so `ROUND` cannot be shorter with these tiles.
- The places of the tiles were found for the shortest slowest loop, with straight distances in place of wires. Then each pair of neighbours was searched alone, with the tiles around it as obstacles, until both ways had the time that was needed. Put together it worked at once.
- A plain tile has a near and a far way out. Mirrored tiles are there to let each loop have as many of the near ones in both directions.
- The head starts on the wire before the gate of the cell 4, so it gets to all the sides by itself. The tail is a signal on the wire between both delays of the cell 3, 99 generations after its gate. Nothing can be put into a `Shift`.
- `FIRST` is measured: it depends on the wire from the source to `A`. So the source has the same number of bits each time, as another shape of it has another wire.
- `row.gif` is made with `--leads 0 -g 0 --until 462 --step 7 --scale 3`, and `loop.gif`, a whole round of 312 generations, with `--leads 0 -g 312 --until 618 --step 6 --scale 4`. `junction.gif` has `--leads 0 -g 0 --until 294 --step 6 --scale 4`.
  `inverter.gif` is a whole round of two bits: `--leads 0 -g 1836 --until 3054 --step 6 --scale 2`.
  `not.gif` is the gate alone, in step with it from the same generation inside. `UPDATE=1 uv run t/inception.py` makes it, and the test compares it.

`example/cpu/interrupt` has the counter of `example/device/seven-segment` mirrored, with a `PriorityEncoder` before the display. The bits go to the devices in reverse, so the highest priority changes each tick, and every digit is there more than once in a round. The places
were found by trying many at random, for a small area and labels beside their lamps. `LATE` is as in `example/device/seven-segment`: only with 13 a bar changes twice, which `t/interrupt.py` finds. Its `interrupt.gif` is a whole round of 16 ticks, from the
first 3: `--leads 0 -g 13224 --until 25469 --step 31 --scale 2`, and then `magick build/Interrupt.gif -coalesce -set delay 10 -layers optimize example/cpu/interrupt/interrupt.gif`.
`example/device/message` is `Rom` between a counter and `SevenSegment`. `Rom` and the counter are mirrored, as the display has its lowest bit at
the left. Two rounds of 96 generations have to fit: `LATE` moves the change of the counter in the round of `Rom`, and is clean from 0
to 11, while what `Rom` gives to the display changes always at the same point of its round, which depends only on the
wires between them. So another place of one of them may make wrong letters flash, which `t/message.py` finds. The cells are the same for each word,
only the electrons differ. The bars have no output, so `check` has nothing to compare. Its `message.gif` is a whole round of 8 letters,
from the first one: `--leads 0 -g 6620 --until 12727 --step 31 --scale 2`.
Its `period4.py`, and the one of `example/device/text`, have signals 4 apart, only to compare. The inputs of the displays for 4 are 33 cells apart and not 40, so the counter
fits only with the last shape of `And`, chosen by hand. The places were found by trying many at random. In the one here a `LATE` of 2 to 4 makes a bar change twice, and 5 to 7 are clean. The displays do not get
faster with it, as the light takes most of the time. The tests check that the picture of a sign that stands still is the same 8 and 64 generations later, which it is not with signals 3 apart.
`example/device/text` is a counter above `CharacterDisplay`, as `example/device/seven-segment`, with the letters in the memory of the display, so there is no `Rom` for them.
It takes more than 700 generations until a letter is complete, so a tick is 16 rounds and not 8. `LATE` is clean from 0 to 8
periods, and with 9 to 15 some pixels change twice, which `t/text.py` finds. The pixels have no output, so `check` has nothing to compare. Its `text.gif` is a whole
round of 16 letters, from the first one: `--leads 0 -g 24640 --until 49095 --step 121 --scale 2`, and then `magick build/Text.gif -coalesce -set delay 10
-layers optimize example/device/text/text.gif`.
`example/device/sign` is a row of `CharacterDisplay` with two letters in each, so a single net brings the bit to all of them. The bit comes to them about 160 generations apart, and so
at any point of their rounds of 96. With one bit of the address this is harmless, as there is only an old one and a new one. More bits would need the same point for all, as
`LATE` in `example/device/text`, and a `Cross` for each branch. A tick has to be longer than the way to the last letter and its change together, or the whole word is never there: this
limits `LETTERS`. Its `sign.gif` is a whole round of both words, from the first one: `--leads 0 -g 6600 --until 12569 --step 127 --scale 1`, and then `magick build/Sign.gif
-coalesce -set delay 10 -layers optimize example/device/sign/sign.gif`.
`example/device/ticker` has a `BitSequence` with one electron for each letter, in the first of the 8 rounds that a letter has. The way from it to the first display has to be a multiple of a round, 96, or
all the letters are other ones: the 64 in its place is where `Q` is in the turned loop, so a change of `LETTERS` or `TICK` may need another number. The framework does not
see that, only `t/ticker.py` does. A letter is complete about 1000 generations after its signal, when the next one is on its way already. Its `ticker.gif` is a whole round of 16 letters,
from `HELLO` on: `--leads 0 -g 4936 --until 17001 --step 127 --scale 1`, and then `magick build/Ticker.gif -coalesce -set delay 10 -layers optimize example/device/ticker/ticker.gif`.
The main `README.md` shows only its pixels, `screen.gif`: `magick build/Ticker.gif -coalesce -crop 957x193+8+411 +repage -set delay 10 -layers optimize example/device/ticker/screen.gif`.
`example/cpu/ram` has the memory in `ram.py`, for the tapes of `circuit.py` and for the keyboard of `store.py`. The multiplexers are in a line as the switches of `Decoder` are, so neither side has a crossing. There is
one `Cross` where the address parts to go to both sides, and three where `D` goes over the wires of the decoder. All is upside down, with `D` from below, so that the cell 0 is at the top. The
framework would not find room for a wire that is 100 generations longer, so `WAIT` is given, and the rest is made equal by loops. The places were found by trying many at random, for the smallest area and delay. They depend on
the order of the connections. Orders begin at multiples of `BITS` periods, and nothing else has to be in step with the loops of the cells, as `W` and `Q` of a `Memory` belong to the same place in a slot. So the pause in
`store.py` is such a multiple too, which `wait` of a `Stream` would not keep. Its `ram.gif` is a whole round of 8 orders: `--leads 0 -g 1152 --until 1336 --step 8 --scale 3`.
`example/cpu/arithmetic` has the loan for the subtractor in `OPERATIONS`, for the loops of `circuit.py` and for the filter. Words have 9 places, so `together` is 9, and the silence after them does no harm, as nothing is borrowed
any more then. Its `arithmetic.gif` is a whole round of 9 bits: `--leads 0 -g 540 --until 592 --step 2 --scale 4`. The filter has its own `parse` and `calculate`, much like the ones of `example/cpu/bitwise`, as each example is
a project that stands alone.
`example/cpu/bitwise` has a row for each gate in `circuit.py`, without pins, as 17 inputs would be too many for `check`. `bitwise.py` has the same gate alone between long wires, with `wait` and `together` of a `Stream`, so an
answer comes before the next line is read, as a filter in a pipe needs. `place` chooses the shape before the circuit is compiled: the port of the output is known only then, and the wire behind it has to be straight. Its
`bitwise.gif` is a whole round of 8 bits: `--leads 0 -g 480 --until 526 --step 2 --scale 4`.
`example/network/ping` has the circuit in `echo.py`, as a nested one for the picture of `circuit.py` and alone for `pong.py`. It cannot be drawn flat, and a program that tried each place for one `Cross` found one only
when the type is cleared at the end (`reply`), or before the shift register with one `Shift` more. The places were found by trying many at random, for the smallest area and delay, and depend on the order of the connections.

- `echo()` gives the reply `WORD` slots later, as `Shift` is not seen in a delay, so `pong.py` sends `WORD` empty slots at the end and leaves out the first answers. `wirematrix run` would show the bits moved by 16.
- After the second round the adder gets the rest of the message, and a carry may stay in it. It is gone with the first pair of zeros, and the type of the next request has some, so requests may follow without a pause.
- The reply has `ffff` as its checksum where adding up everything would give `0000`. Both are 0 in this sum, and whoever checks it takes both.
- `pong.py` has no test with `socat`, as that needs Linux and root. After a change build the image of its `Dockerfile` and ping it, also from inside with `docker exec wirematrix-ping ping -c 2 127.0.0.1`.
- It gets the messages in datagrams of UDP, as these keep their borders. `socat` ends a message of TCP by closing its half of the connection, and `Pyjo.IOLoop.Stream` closes both then, so there would be no way back for the reply.
- The filter of ICMP in the option `setsockopt-socket` is needed with UDP. When nobody listens on the port, the system says so with a message of ICMP, `socat` gets it and sends it to the same port, and so on for ever, by thousands.
  The bytes of the filter are for a little-endian computer. It also keeps the own replies out when a computer pings itself, which `reply` does once more.
- `-t` is how long `socat` waits for a reply, which takes long in the window of Golly. The default is half a second.
- `echo.v` has no test, as that needs Yosys and a compiler of C++. After a change of it or of `echo.py` make C++ of it with `write_cxxrtl` and compare the replies, also with the checksums of `AROUND` in `t/ping.py` and with messages that follow without a
  pause. The gates after `synth` can be compared in the same way. The numbers in the README are from `stat` of `synth_ice40` and `synth_xilinx -noiopad -noclkbuf`, and the transistors from `abc -g cmos2` with `stat -tech cmos`.
- The code for x86 in the README and `echo.wat` have no test, and the 14 instructions of `echo.wat` are in the README as well. They give the same replies as `echo.v`, also `ffff` for the other 0. A shorter one, the remainder of a division by 65535, would give `0000` there.
- The files in `chip` are made from `echo.v`, so make them again after a change of it: `echo.gds` with LibreLane as in the README, `chip.png` with `klayout -b -r draw.py` in the same container and with
  `QT_QPA_PLATFORM=offscreen`, and `both.png` of it and of `echo()` exported as a png, with ImageMagick. `echo.svg` is `netlistsvg` of what `prep -flatten` and `write_json` of Yosys give, with a white ground for the dark mode of GitHub.
  The numbers in the README are in `metrics.json` of the run. The chip is so small that the size and the distance of the power lines have to be given in `config.json`, or none of these fits.
- `chips.png` has three chips, each 3 pixels for a micrometre, drawn with the colours of `draw.py`. The other two are made with LibreLane as `echo.v` is, with `chip/model.json` and `chip/wireworld.json`, of `Echo.model.v` and of
  `render_entity(echo(), 'Echo.wireworld.v')`, which is not kept, and neither are its 16 MB of GDS. The sizes in the README are `design__core__bbox`, and the wires `route__wirelength`. `Echo.wireworld.v` has warnings about slow signals in the corner
  `ss_100C_1v60`. Their netlists answer pings as `Echo` does, tried in `iverilog` with the cells of SkyWater. Compare them again after a change of `echo.py`.
- macOS does not send datagrams of more than 9216 bytes (`net.inet.udp.maxdgram`), so larger pings get no answer there. The event `error` tells it, and the next ones are answered.
- The circuit works within the event `message`, so the event loop stands still for that time and the next messages wait in the socket. With `recv_p` or `iterate` in place of the event, Ctrl+C may come in the middle of a promise,
  which writes warnings of asyncio or loses it.

Its `ping.gif` is a whole round of the request: `--leads 0 -g 864 --until 1294 --step 2`.
`example/network/udp-echo` has the circuit in `swap.py`, and `circuit.py` and `server.py` as `example/network/ping` has them, with the same reasons for UDP and for the events. Each stage swaps two words with XOR, which takes 7
elements, and needs no crossing. Multiplexers need the same two shift registers, but two windows. The places were found by trying many at random, for the smallest area and delay: first each stage
alone, and then both as nested circuits with the shift registers below. They depend on the order of the connections.

- `check` sends fewer slots than it takes until the first window opens, so it does not see any swap. Only the packets in `t/udp_echo.py` do, in all the engines.
- The reply leaves `LATE` slots after the packet, as `Shift` is not seen in a delay.
- The packets come from a `TUN` and not from a raw socket. `IP4-RECVFROM:17` of `socat` crashes (1.8.0.3 and 1.8.1.3), and the system would also answer itself, that the port is closed. In the network of the `TUN` only the circuit answers.
- `UDP4-DATAGRAM` and not `UDP4`, as the second one is a connection, and `socat` ends when nobody listens on the port.
- `asks` lets only through what has the ports at the place where the circuit swaps them. Port 7 as the source is refused, or two such servers would send a packet to each other for ever.
- After a change build the image of its `Dockerfile` and send something, as in its README. `t/udp_echo.py` has no `TUN`, as that needs Linux and root.

Its `udp-echo.gif` is a whole round of the packet: `--leads 0 -g 3456 --until 5176 --step 8 --scale 3`.
`example/cpu/mov` has all its tapes in time without any number to measure, as the `BitSequence`s start together. Only `LATE` is about time, and not for the registers, which are right with 0 to 15: the way to the lamps of B is about 130
generations longer than the one to the lamps of A, so without it A would show the next number before B shows the one it took. `t/mov.py` looks at the lamps for that. The tapes, both columns of lamps and the labels have fixed
distances, and the rest of the places were found by trying many at random, for the smallest area and delay. They depend on the order of the connections. Longer tapes, for a larger `TICK`, have room only in a row above the registers, and the circuit is about twice as slow then. Its
`mov.gif` is a whole round of 8 orders, from the moment when A gets the 5: `--leads 0 -g 1008 --until 1768 --step 8 --scale 3`.
`example/cpu/add` has B as the target, so `MOV B,A` is an addition of nothing and no multiplexer is needed. `TICK` has to be one more than a multiple of `ORDERS`, or the tapes, which have one place for each order, do not give them in turn.
`TICK * STEP` must not be shorter than `Circuit.loop`, and here both are 486. The framework does not see that, as the clock has a `pace`, so `t/add.py` checks it: with a loop of 504 all the orders are right but the second `ADD` in a row. Not each
`TICK` has a `Clock` that is folded well: 49, 65, 81, 105 and 121 have, and the ones between them are long strips. The next larger one is 105, for a layout with a longer loop.

- The circuit cannot be drawn flat, and the order of the elements is what keeps it at six `Cross` and two `CrossAnd`: the ways back of B3 and B2 go over everything and the ones of B1 and B0 under it, and on each way the gate for `ADD` stands before the crossing with
  the order for B. The places were found by annealing from a layout made by hand, for a loop of at most 486 first, and then for the area and delay. They depend on the order of the connections. The labels are placed after the wires, so they change nothing.
- Two outputs, `Q3` and `Q0`, leave from a `Cross` in the loop. The framework takes what comes back as late by whole periods, so their `delay` is about 430 generations less than the real one, and the bits seem to be from different orders when they are read in
  the same slot. `results` adds the difference.
- Its `add.gif` is a whole round of 8 orders, from the moment when A gets the 5: `--leads 0 -g 4164 --until 8036 --step 32 --scale 2`, and then `magick build/Add.gif -coalesce -layers optimize example/cpu/add/add.gif`.

`example/cpu/program` has a phase that the framework does not see, as in `example/device/seven-segment`: `LATE` is clean from 1 to 14, and with 0 and 15 the memory sees an address that changes, which `t/program.py` finds. The memory needs all the bits of the
address at once, while the ones of a `Counter` come one after another, so `WAITS` holds the lower ones back. A wrong word is worse than on a display, as a register keeps it. The `Shift` on the way of `JMP` is there for the framework: without it the tick at
the gate would have to wait for the whole way through the memory, with loops of 843 cells in its wire. `TICK` has to be a multiple of 96 and longer than the way from a tick to A, about 1050 generations. B changes only around the next tick, so
`results` reads it in the slot of that one. The places were found by trying many at random, for the smallest area and delay, and depend on the order of the connections. The labels with coordinates are where no wire goes, as the other places beside those lamps are taken.
The cells repeat themselves after two rounds of the program, as a bit of the counter may keep a 0 in two ways, so a few electrons there jump at the end of `program.gif`. It is one round of 6 orders: `--leads 0 -g 6720 --until 13600 --step 32 --scale 2`, and then
`magick build/Program.gif -coalesce -layers optimize example/cpu/program/program.gif`.
`example/sequential/register` has the clock crossing each data wire, and `RIGHT` is what makes it neat: the way of the clock to the next bit
is as long as the data wire gets longer, so no wire needs loops and all the outputs have the same delay, which the test
checks. For that `RIGHT` has to be a multiple of 6, and the way down between two crossings not longer than the way to the
right. Its `register.gif` can be made in the same way, with `--leads 0 --until 438 --step 2 --scale 3`.

When there is a circuit in two rhythms, in an example or in the library, its name ends with For and the distance of its signals, as `FlipFlopFor4` and `FlipFlopFor6`. In an example the usual one may do without it, as
`FullAdder` beside `FullAdderFor4`. The one for 4 is not called fast, as its results follow each other sooner, but each of them takes longer.

What an example works on, such as the numbers to add, is an option of its script, read with `Pyjo.GetOpt` under `__main__`. The
defaults are constants of the module, and the circuit in the variable is made with them, as `check`, `export` and the tests import
it. Under `__main__` it is made again with the options, for `open`. An option is limited to what the layout has room for, as more
bits need other places. `t/examples.py` runs the scripts with options. `example/basic/xor/circuit.py` writes `XorWires.rle` into the current directory.

`throw.py`, `draw.py` and `news.py` are the examples `dice`, `pseudo-random` and `ticker` with the keyboard and the screen. What comes to the standard output is read from
outputs only, never from lamps or pixels. So `table` in `throw.py` has two `Cross` for the wires out of the lamps.
They share `lamps` and `row` with the `circuit.py` beside them.

- The world stands still when the next line is asked for, so in the window of Golly the picture of that moment stays. All the lamps and pixels have to be right then, which is what `REST` and
  `SEEN` are for, and the tests look at the cells in this moment. `SEEN` is the middle of the part of a tick, from 240 to 480, in which no display changes.
- A generator that gives the slots goes on only when the next one is asked for, and all the answers until then have been given. So `show` is called there, and not where the answers come.
- `Stream.start` is the generation of the first slot. It is a multiple of the period only, so `news.py` waits for the next round of 96, or all the letters would be other ones.
- `ROLL` is `Circuit.loop` of the die. The places of both crossings were found by trying many at random.
- `Draw` has no input, and `limit` throws away what cannot be shared fairly. 4 bits at a time go through all the 15 numbers, as 4 and 15 have no common divisor.

The examples teach as well, so their comments and READMEs describe the circuit as an electronic one, what it is for and
how it behaves, and then what in WireWorld and in its construction makes it work. How the script uses the framework is not
explained there: that is in the main `README.md`.
In their functions a blank line separates the logic, which is the elements and the wires between them, from what only shows it,
the lamps and the labels. Within each of them another one separates the elements that are added from the wires that connect them,
unless it is a single element with a single wire. An element that makes its own cells goes to a file of its own, or its drawing
hides the circuit. The order of the connections may change the ways of the wires, so compare the circuit after such a
move.
The elements of `library/` are described the same way: the docstring of a class tells what the element is for and what
is special about it in WireWorld, and a comment above each shape how that shape works. Follow the electrons
generation by generation before you write one, as the diagrams are easy to misread.

## Linting, formatting and types

[Trunk](https://docs.trunk.io) runs the tools of `.trunk/trunk.yaml`, a subset of the configuration of
Pyjoyment: ruff and pyright for Python, Biome for Markdown, JSON and YAML, taplo, yamllint.

- `trunk fmt --all`, and `trunk check --all --no-fix`. Without `--fix` or `--no-fix` it waits for an
  answer. Any `trunk` command installs git hooks, which format on a commit and check on a push.
- pyright needs `.venv`, so run `uv sync` before it in a new clone.
- Pyright is in its strict mode for everything, the tests as well. An empty list or dictionary needs a
  type (`paths: list[Point] = []`), and so does each parameter and result of a function.
- The package has `py.typed`, so the types are a part of its interface. `Model` in `entity.py` is what
  the class of an element has to have.
- `Part.at` and `Endpoint.at` are never `None`: they raise a `CircuitError` until a place is found. The
  attribute `place` is the one that may be `None`.
- pyright takes a variable of a module as the union of all that is assigned to it, when a lambda reads
  it. In a test, a new name helps.

## Libraries

[Pyjoyment](https://github.com/pyjoyment/Pyjoyment) is the only dependency, for the runtime and the
tests. Use its modules for the generic work, in place of `argparse`, `pathlib`, `tempfile`
and `json`: `Pyjo.GetOpt`, `Pyjo.File` (`path`, `tempdir`), `Pyjo.JSON`,
`Pyjo.Test`. The usage of the command is the docstring of `cli.py`.

## Timing is part of the correctness

- Inputs of a gate have to arrive in the same generation. With a skew of 1 to 4 the XOR lets a
  signal through instead of cancelling it. Whatever connects elements has to equalize the delays.
- `delay` counts from a head on the input port to a head on the output port. It has to be the same
  for each combination of inputs; `probe` refuses an element where it is not.
- `period` of a definition is a `Period`, a range. A single number means that the element works in each period of
  so many generations (`Variant.clocked`), as one with a clock or a memory inside, and takes signals at multiples of
  it. `clocked` is a field of its own, as electrons do not tell: a flip-flop has none when it is off, and
  a circuit has some on its wires. A circuit is `clocked` when one of its parts is.
- `period` depends on the data: the XOR passes with period 3 when only one input is used and fails
  with 4 when the inputs change. That is why the stimulus of `verify` has every combination
  followed by every other one, and why single pulses prove nothing about the period.
- `logic()` has no notion of time. It is called once per slot (one period), and the framework adds
  the delay. An element with a state keeps it in `self`.

## Circuits and wires

- `Circuit` has the interface of `Entity` (`element`, `input`, `output`, `logic`) and compiles to a
  plain `Variant`. So `verify`, `render_entity` and `dump_element` take it as it is, and it can be a
  part of another circuit. `Circuit.add` must not wrap it in an `Entity`: the signals would be set on
  attributes that its `logic()` does not read.
- An object with the attribute `element` makes its cells itself, one without it has `shapes` in its class.
  `Wire`, `Delay` and `Clock` are the examples to follow for other elements with parameters.
- `Clock` is a loop with as many cells as generations. No loop of 5 cells keeps from touching itself, so
  it is made of 10 with two electrons, and the one of 3 of 6. Its `delay` is the generation of the first
  signal, so the wires of a gate are made equal for the signal that starts with the clock.
- `Clock` with `pace` has the cells of a `Memory` with a single 1, and a period of `pace`. Without it the period of the clock is the time between its ticks, so
  the gates around are chosen for any fast signals that divide it, and the loop is a ring that is not folded.
- A signal moves to any of the 8 neighbours in one generation, so the delay of a wire is its number
  of steps, `max(dx, dy)` without obstacles. A corner of 90 degrees would be cut by the signal, which
  is why `Wire` refuses a path that touches itself. A shortest path never does.
- The router works within the bounds of the placed elements and pins first, and then within a margin
  on the sides without pins. A side with a pin never moves: the pin has to stay on the edge, where
  the wire from the outside reaches it without meeting anything.
- Elements without `at` go into columns by their depth (`arrange`), each one at the height where the
  wire from what feeds it is straight. Within a column they are in the order of a walk from the
  outputs through the inputs from top to bottom, which has no crossings when the circuit is a tree.
  Larger distances are tried when the wires do not fit.
- Pins without `at` are placed by trying: `placements` gives places, the most promising first, and
  the first ones that compile are taken. The order of pins along a side decides whether wires have to
  cross, so other orders are tried next, and then larger distances. All attempts take time when
  nothing fits, so `route` has to fail fast: it is a plain breadth-first search from the end, and
  turns are counted only among the shortest paths.
- The search keeps the cells as bits of one big number (`Field`), so a step of the wave is a few shifts, however
  many cells it has. `Grid.run` does the same with the electrons. Going from cell to cell is slower, even with
  A*, as most of the time goes to attempts that fail, and these visit all the cells. `Layout.beside` is kept up
  to date for the same reason.
- WireWorld has no state for a comment, so labels are conductors with reserved cells around, which keep
  electrons away. They are not elements: without ports, one would count as a clock. A label near something
  is written after all wires, on the sides without pins, as cells there cannot move a pin off the edge. The one of a
  pin does not go behind the wire of another pin when there is a place nearby, as it would look like its label.
- All wires are routed as short as possible first. Then, from the inputs to the outputs, the wire of
  each early signal gets loops (`lengthen`). An even number of steps takes a loop over 4 cells of a
  straight part. An odd number cannot come from such a loop, so one that ends a row lower and takes
  5 cells is used once.
- When no loop fits, a diagonal part goes around a corner instead (`_bend`), which adds up to its own
  length less one, and may make a straight part for a loop.
- The wires of one source are a `Net`. A signal goes along it as a wave, and it works exactly when each
  cell is as many steps from the source as its path says, and has at most two cells one step before it.
  Then wires may touch where they part, which a branch from a straight wire cannot avoid. `Net` checks
  this rule, so whatever changes a path has to make a `Net` of all the paths of its source again.
- `branch` finds a wire that starts along the others. It never delays a signal to share more cells: of
  the equally fast ways it parts as late as possible. When the wires do not fit or cannot be made equal,
  the circuit is routed again with `early`, as only the cells after the parting can get loops.
- An electron next to a parting would get into the other wire backwards, so `Net.electron` refuses it.
  `Circuit.started` has the arrivals of all the electrons, as one on shared cells comes to many sinks.
- `lengthen` searches for room and is slow for thousands of steps. `Delay` lays its loops out
  directly in an empty rectangle, so use it for long delays.
- Wires are routed in the order of the connections and never moved, so an earlier one can block a
  later one. Changing the order in the code can help.
- The delay of a circuit is calculated from its parts. `verify` compares it with the simulation, so
  a mistake in the calculation does not pass.

## Simulation

- `Simulation` keeps a queue of arrivals of signals and calls `logic()` when some come to an element.
  So its cost depends on the number of signals, not on cells or generations. `Circuit.logic()` is
  simpler still: one slot, without time.
- An element that is not `clocked` answers only to signals. Without one it does nothing, as a passive pattern of WireWorld
  cannot make an electron. An element without inputs fires each period, as a clock.
- An element with inputs that is `clocked`, such as `Nand` and `FlipFlopRS`, has its `logic()` called each period,
  with or without signals. All of them have the same phase, a slot starts at each multiple of the period,
  so electrons in a definition are placed for a signal on the inputs in the generation 0. `_equalize`
  makes the inputs come at such a multiple, which is why no element has a phase of its own to set.
  A signal at another time is refused.
- Such an element worked before the generation 0 too, so the model starts it early enough for what is on
  its way inside. What left it before is lost, as the wires after it are empty at the start. The first
  outputs of a circuit of such gates are therefore not those of its table of truth.
- An idle `Nand`, `Nor` or `Not` gives a signal each period, so what it feeds has to be at least as fast. With the clock
  of 4 the first variant of `Xor`, with its 5, is not, but the second one is. That one takes 9 generations instead of 4, so
  it is not the default.
- Shapes of one logic with different delays or periods are variants of one element, not elements.
  `Circuit._choose` takes for each part the first variant that works with the distance of its signals
  (`_pace`): the period of the circuit from the pins, the one of its own clock from a clocked element, and the
  common divisor of what comes in from the others. The period is the smallest one that suits all, and with a
  clock a fast variant is preferred to a slower circuit. Without a clock nothing sets the pace, so the first
  variants are kept unless `period` is given. A clock counts when it is in the first variant of an element: `And`
  has one only in the last variant, so it does not make a circuit fast.
- An output is not faster than an input without which it is always silent (`Entity.needs`, tried out with `logic()`). So what an `And`
  lets through with a slow clock counts as slow, also when its other input is a flip-flop that gives a signal in each period. An
  element with a state has no such inputs, as its output may come from an earlier signal.
- What cannot keep the pace is a `CircuitError` when the circuit is compiled. The simulation still finds
  signals that are sent, or put on wires, at a wrong time.
- A nested circuit keeps its variants, as its shape is made when it is added. Only `_pace` looks into it, with
  the signals of the outer one.
- A feedback loop is cut where the output of a `registered` element comes back (`Circuit._returns`): what it gives in a slot does
  not depend on the inputs of that slot, so all the others can be ordered after it. All such connections within a loop are cut,
  also from one flip-flop to the next one, as each cut makes the way that has to be done between two ticks shorter. Only for the
  arrangement of elements just the connection that closes a loop is left out (`_closing`), or they would all be in one column.
- The signal that comes back cannot meet the others in the same slot, as it needs time. It comes some periods later, in time
  with them, and that is right as long as the memory has not changed in the meantime. `Circuit.loop` is the
  time for that, and it is exact: one period less gives wrong results, which the tests check. `Circuit.logic()` is one slot without
  time, so it is the circuit with ticks far enough apart. The simulation has the real times, so it agrees with the cells for faster
  ones as well.
- Elements that get only what comes back have no slot of their own to keep, so `_equalize` starts them as late as what they meet
  allows (`free`). Without it a loop would be longer by the way of the clock to the flip-flop.
- `Composite` makes a shape of a circuit. Unlike a circuit that is a part of another one, which the simulation
  goes into, it is an element with its own `logic()`, delay and period, and `check` compares it with that logic.
  So it can have variants next to a `Shape`, and a composite with a clock is taken after it has worked for a
  while (`settled`): the electrons of its idle state are in its cells, as in the diagram of `Nand`. With a loop of many periods
  inside, as of a `Memory`, `turn` tells how many. The cells are taken after whole turns, so that `logic()` starts where the loops do. It is
  not found by looking, as an element whose clock is not the one that it says would then pass as one with a longer turn.
- `Alarm` has a state only in its cells: its `logic()` is the one of a wire, so `check` does not look into the ring, and
  tests do. The ring is an `Or` whose output is one of its inputs, which is why electrons go around in one
  direction and never get back to the wire. The larger ones of `Alarm(n)` get a signal each time an electron of the
  ring before them passes, and fill up with electrons, so they are brighter. A shape for others, as `FullAdder` in `four_bits.py`, is made without
  lamps.
- `Cross` has a small shape for a period of 5 and more. For faster signals it is made of three `Xor` of the
  fastest variant: with M = A xor B, A xor M is B and B xor M is A. The router does not add crossings itself.
- Several variants for the same period are welcome, as one that is larger or slower may fit a circuit better. `_choose` takes only the first one that
  works, so the order in `shapes` matters: first the ones without a clock and with inputs at the left and outputs at the right, as elements without `at` are placed
  for such ports. The small `Cross`, `Xor` and `Xnor` for a rhythm of 4 have `B` at the right, so they come last and are taken with `variant`.
- `CrossAnd` is for a signal that opens the gates of three or more wires in a row: such a net cannot be drawn flat, as its wire, the one
  that collects the results and the outside are three points that each gate has to reach. It is cheaper than `Cross` with `And`, as
  "A and not M" is "A and B" for M = A xor B. The mix has to be a xor: `A` must come back from it and `B`, whatever `B` is.
- `Multiplexer` is `B xor ((A xor B) and not S)`, and not two `And` with an `Or`: it is smaller and without a clock, needs `S` once, and has `S` beside `A` and not between `A` and `B`. Two of the usual ones with a common
  `S`, with all inputs at one side and the outputs at the other, cannot be drawn flat, and two of these can. All shapes have the ports in the same order.
- `NotAllEqual` is `(A xor B) or (B xor C)`, with the cells of both `Xor` and the `Or` in one piece in its first shape, which was found with a SAT solver. Without a clock such a search takes a second for each size, as all that has to be given is one slot
  with each combination from the idle state, and the idle state again at its end. With signals 6 apart nothing was found that is idle again so soon. The shape is the one for 7, and it works for 6 as well, which only the test bench told. 5 is too fast for it. `B` goes to both
  halves, so it has to be between the others.
- `Demultiplexer` is two `Nimply`, and `Z` is "`A` and not `Y`", so `S` goes to one gate only and nothing crosses. Its small shape is the one of Jakester's page, with `A` and `S` cut so that
  both come together. As no signal of `S` is needed for `Z` to be silent, there is no clock.
- `Decoder` with all inputs at one side and the outputs at the other cannot be drawn flat with 6 or 7 gates of two inputs: a program tried all the networks of `Nimply`, `Xor` and `Or`, in each order of the pins. With 8 it
  can, and the best that was found is 8 `Nimply`, or four `Demultiplexer`: "3", "2" and `A0` take the signal of `E` off a line one after another. A tree of three needs a `Cross`. The places of both shapes were found by
  trying many at random, from a start made by hand, as places at random alone never fit.
- `PriorityEncoder` with all inputs at one side and the outputs at the other cannot be drawn flat with 4 to 6 gates of two inputs, as the same program found, and 5 are enough for its logic. With 7 it can, also with the pins in the
  order of their numbers: the `Xor` carries what the lower half has to know about `D3`. The places of both shapes were found by trying many at random, for the smallest area and delay.
- `Nimply` has no clock, but for the last shape. The large one is the upper half of the large `Xor`. In the small one a signal of `A` lights the bar as well, so
  a `B` 3 or 4 generations later would find it not ready, and this is why it needs 5.
- `Xnor` is a shape of `Xor` with one of `Not` laid over its end, for 4 with one cell in common, and with the loop of `Not` in time with what comes out there. For 6 the middle of the bar of `Not` is the
  `Y` of `Xor`. Any closer and they do not work. The electrons of the loop are turned back by the way of the signal through `Xor`, as the
  diagram of `Not` is for a signal on its own input.
- `Imply` is `Nand` with a wire in the place of the inverter of `B`, so it has a clock, while `Nimply` has none. Neither has a `symbol`: in IEC
  60617-12 they are an OR and an AND with a negated input, and a text could not tell which input it is.
- `Not`, `Nand` and `Nor` are made of the same inverter: a loop of 4 cells with one electron, whose way out a signal on the
  input closes for one round. `Not` is one of it, `Nand` joins the outputs of two,
  `Nor` joins the inputs of one.
- The last shape of `Not` has another way: its loop sends a signal to both sides of a small ring, and the one that is late ends at three heads. It was found with a SAT solver that was asked for few neighbours and no three cells that touch each other. With at most 3
  neighbours, or with a single cell that has 4, nothing was found in short searches, which proves nothing. It is the fastest one for 6, but it stands last, so that circuits with a clock of 6 keep their wires. `example/device/inception` is made of it, as each neighbour costs wires there.
- The other variants of these gates for 6 are a loop of 6 cells whose signal passes the middle of a bar of 3 cells. A signal on
  the input lights the whole bar at that moment, and a cell with more than two heads around stays dark. The signal
  of the loop does not get back to the input for the same reason: it lights the whole bar as well.
- An element gets variants for both 4 and 6, unless a range covers them. 4 is taken when everything works with it, as the
  smallest period wins, and 6 lets `Xor`, `And` and `Cross` keep their small shapes. A clock of 6 comes
  second in `shapes`, so that a part keeps the faster one when a multiple of both, such as 12, is asked for.
- `FlipFlopRS` is a loop as long as the period. An electron comes into it through a bar of 3 cells, one of them in the
  loop, which lets it go in one direction only, and a bar as in `Not` stops it. The output leaves the loop behind that
  bar, or a signal on `R` would show one period late. Both signals meet the electron in the same generation, which is
  why `R` wins and why the wire of `S` is bent inside. The loop of 4 at the side of the variant for 4 lights the bar in each
  period, one generation after a signal on `R` would. Without it the electron that passes lights the bar one generation
  later still, and the bar is not ready for the next signal on `R`.
- `FlipFlopD` is `FlipFlopRS` with an AND-NOT gate: `S` is `C`, and `R` is "`C` and not `D`". Its `delay` is one period less than
  the way of the signal through the cells, so what `logic()` gives in a slot is the state from before it. Only an
  element with a state can do that: a `Delay` of one period does not move a signal to the next slot, as `_equalize` makes
  the other inputs wait for it. So whatever passes bits from step to step, such as a register or a counter, needs it.
- `FlipFlopT` is an XOR of one cell in a loop as long as the period: two heads from `T`, one from the loop. `Q` is the old state,
  as in `FlipFlopD`, so `And` of `T` and `Q` is a carry. For 6 the way through the cells is as long as the period, so its
  `delay` is 0. The shape for 6 was found with a SAT solver: the cells and their states in each generation are the
  variables, and the signals of a row of slots are given. Such a search needs a row where each state is kept for some slots as well, and
  for 4 also that the idle state repeats itself, or it finds patterns that work only for that row. So check what it gives with a
  long row of random signals.
- `FlipFlopJK` is a `FlipFlopT` and a `FlipFlopD` side by side, and its state is the difference of both. With the textbook way, where `Q` comes back to gates at the inputs, the
  loop is longer than a period. Here no wire goes back, so it works in the period of the flip-flops and has no `loop` of its own. The same state may be kept in two ways, so the cells of a circuit
  with it may need two rounds to repeat themselves. A single pattern of cells for it was not found by the SAT solver within 20 minutes on 11x11 cells. The places of both shapes
  were found by trying many at random.
- `Lamp` and `Alarm` are two elements and not one with an option, as they show different things: what is there now, and what has been
  there once. `Lamp` is the same on both sides of its axis, so the two electrons of a signal come together at the opposite side
  of each ring. Any cell that breaks this leaves an electron that goes around for ever.
- A flip-flop with `on=True` has shapes of its own, made by `turned_on`: a signal comes on its inputs, and the cells are taken `SETTLED` periods later. So there is no second diagram, and the same function does for the `Composite` of `FlipFlopJK`.
- `Simulation.word` adds the delay of the output itself and goes forward to the last bit. So `start` is a slot of the inputs, and what waits in a `Shift` has to be added to it.
- A simulation starts with the state that an element had when it was added (`Part.fresh`), as in the cells, and not with what
  `Circuit.logic()` left in it.
- `Memory` is a loop with an electron for each 1, folded so that each pair of rows holds the same number of bits. Its logic counts the
  periods from the generation 0, as nothing else tells which bit comes. `delay` of a tap is below the period, and the whole periods
  go to `logic()` as an older bit: at the start this one is already on its way in the loop, while the framework takes a signal with a
  longer delay as one that has not left yet. An exit right behind a turn leaves from the turn, or it lights up one generation late.
- `BitSequence` is a `Memory` without a write, as a class of its own, because it has another role: it does not remember anything, it is the data that a circuit has inside. Its cells are the same, so one can take the place
  of the other without any change of the wires. Use `BitSequence` for data, `Clock` with `pace` for a single signal in each round, and `Memory` for what is written. It is not called a port, as nothing comes in from outside: for that
  are the inputs of a circuit with `Stream` and `SerialPort`.
- `Memory(write=True)` is `FlipFlopD` with its loop cut open at the gates, so its two sets of gates (`GATES`) are the ones of the two shapes
  there, for 4 and for everything longer. In the one for 4 the turn is a cell longer than in the flip-flop, or the rows
  that come and go would touch, and the way of `W` to the lower bar is a cell shorter for that. Electrons near the gates light cells beside the
  loop, so these have to be in the start state too (`beside`). `Q` leaves before the gates and `Tap` behind them,
  on the outer side or at a turn at the right (`turns`), of which there is one for each pair of rows. A tap in the same
  period as the write would depend on `D`, so it would not be `registered`, and that is why the first ones are refused.
- `Shift` has the cells of a `Delay`, but its `delay` is 0 and `logic()` keeps the bits, so nothing waits for what is inside. It is `moving`
  too. A `Delay` in its place would be made equal with the other wires, which take the same time then, and nothing would come later.
- `Serializer` is a row of `CrossAnd` with a `Shift` of one period between the bits, so no wire is measured by hand. The data of the lower
  bits wait for the order in folded wires at the top, about 4 rows more for each bit. How high they have to be is not regular, as a wire
  may miss a single step, so `register` tries one height after another. The start (`HIGHER`) is only there to save time: with 16 bits an
  attempt takes about a second. The last gate has a `Z` that leads nowhere. Its `logic()` mixes two numbers that overlap, as the cells do.
- `Deserializer` has a `Shift` of one period between the bits too, and another one before the first bit, as `C` comes a period after the last bit. So the same signal ends a number and begins the next one, as
  `Start` of `SerialComparator` does. A wire for the data, one for `C` and the outside are three points that each flip-flop has to reach, so all the bits but one need a `Cross`. The small ones are cheaper than the other way, two `Xor` for a
  bit with the data inverted before. The way of the data from bit to bit must not be shorter than the one of `C` and a period together, or the difference adds up and
  8 bits fail where 4 work. The places of both shapes were found by trying many at random, each time with 16 bits as well. Its outputs are not made equal, as what follows does it.
- `Counter` has for each bit a `FlipFlopT` that counts and a `FlipFlopD` that takes its state at `R`, and the number is the difference, as in `FlipFlopJK`. The textbook way, where the state comes back to turn over what is 1, is a loop longer than a period. So there is
  no loop inside, and the circuit around it has the only one in `Circuit.loop`. `R` and `C` go along at two sides, and the number leaves through a `CrossAnd` over the carry, so nothing crosses. A `Nimply` keeps `C` out when `R` comes.
- `R` has a `Delay` from bit to bit, as its straight wire is faster than the carry, and the difference would add up. Its length (`wait`) is the one with which all the bits are equally far apart in time up to 16, which the test checks. With a few cells more or less a shape for
  4 bits works, and one for 9 has no room. So try 16 bits after each change of a `Plan`.
- `Carry` of `Counter` has a `Shift(1)`, so it belongs to the next period. Without it this output would depend on `C` of the same slot, and the element could not be `registered`, as that counts for all of its outputs.
- `Register` is a row of `FlipFlopD` with `W` across the wire of each bit but the last one, as `W`, the data and the outputs are on three sides of each flip-flop, and such a row cannot be drawn flat. The stairs make the way of `W` from bit to bit as
  long as the wire of the data gets longer, so nothing needs loops, and all the outputs have the same delay for each number of bits, which the test checks. So a `Plan` has one step for all the bits, and it was found by trying many at random with 4
  bits. The circuit grows in both directions, so the area grows with the square of the bits. The highest bit is at the top and `W` above it. It is `registered`, so a loop through it is possible.
- `Adder` can be drawn flat, unlike the full adder of the textbooks, as each of its gates gets what the one before has found: `A` goes to one gate, `B` to two and the carry to one. This needs the order of the pins of each bit
  from top to bottom: the carry, `A`, `B`. With `B` above `A` it is not flat. All its variants have no clock inside, as a clock would have to be in time with each step of the stairs.
- From `B` to `Y` a `Nimply` takes longer than a straight wire over it, and the carry has to go through such a one in each bit. So the stairs alone cannot make the data as late as the carry, unlike in `Register`, and `late` of a `Plan` is the rest, in
  loops right behind the pins. Without them it works up to 3 bits: the router looks for room near the gates, where it is missing with more bits. `late` has to be exact, which makes each step the same. The
  places were found by trying many at random with 3 bits, for a small area and delay, and each good one was tried with 5 and 16 as well. So do that after each change of a `Plan`.
- `SerialAdder` has no feedback loop between its elements: the carry is in `FlipFlopD`, which takes `A` when `A` and `B` are equal. So it works in
  the period of the flip-flop, while an adder whose carry goes back through gates, as in `example/sequential/serial-adder`, needs as long as
  `Circuit.loop`. Setting the carry with `And` and clearing it with `Nor` would do the same, but not without a `Cross`: three gates with
  three common points cannot be drawn flat. The places of both shapes were found by trying many at random.
- `SerialSubtractor` is the same with `B` on the flip-flop and the clock from "`A` and `B` differ", so it has no `Not`. Its borrow stays through pairs of zeros, unlike a carry, and only a 1 on `A` alone clears it. There is no
  input to clear it, as that bit tells the sign as well. Its output is `D`, as in textbooks. The places of both shapes were found by trying many at random.
- `SerialComparator` gives in a period the answer about the bits before it, so the `Start` of the next number can take it into flip-flops. `FlipFlopD` does that by itself, and `FlipFlopRS` shows
  its new state at once, which is why there is a `Shift(1)` behind it. With two `Nimply`, for "only `A`" and "only `B`", and a
  common clock for two `FlipFlopD` it cannot be drawn flat: `A`, `B` and that clock, which `Start` comes to, would each have to reach both gates and the outside. The places of both shapes were found by trying many at random.
- `Rom` makes an address into time, so it depends on whole periods that the framework does not see. The loop and the flip-flop of
  a column are a circuit of their own, or the wire from the loop would be made as long as the whole way of the pulse. The pulse
  is made inside, as one from the outside would have to come at a certain period of 16, and each circuit would have to measure it.
  `lookup` makes the circuit twice: the delays of the first one tell when the pulse has to start and by how much each column has to be
  turned, so nothing is measured by hand and the places may change. `logic()` is called for the first time
  `-max(delay) // period` periods before the generation 0, and the pulse starts just then, in both shapes. `check` finds a mistake in it.
  The loops have 16 places for fewer words too, as the columns are the same then. More words need other places in the stages, as `Shift` gets
  too large there. The places were found by trying many at random. In the stage for 4, the `Xor` stands below the `And`, as their wires
  would cross elsewhere.
- `SevenSegmentDecoder` is made by `lookup` too, with other names of its ports. Its columns are in the order in which the wires to the bars do
  not cross.
- `SevenSegment` has no output, so `check` finds only echoes there, and `t/seven_segment.py` looks at the bars. `Doubler` works in periods
  of 3, so its `logic()` is called twice in each period of 6 and gives a signal for the one before too. The wires from it to the bars are
  full, which is why they have to be correct for signals 3 apart, as `period` of `Bar` says.
- `Pixel` is a folded wire and not a `Bar`: a bar whose length is twice its wires is all tip, so it is a rhomb and not a square. The turn is a single cell between
  two rows, as in the loops of `Delay`. Its two halves make it fill twice as fast.
- `PixelDisplay` can be drawn flat only with its wires in the order of `ORDER`, two in each gap (`APART`), and `CharacterDisplay` has the columns of its memory in
  the same order. The router finds all the wires to the pixels itself, but not with each distance of the pins or place of the picture. In a circuit all the inputs of a `PixelDisplay` have to come together, so
  its wires get loops. `CharacterDisplay` has the pixels themselves in it for that reason, as there the wires may be as long as they are. The shape with `Doubler` comes
  first, or the other one, which works with any period, would be taken for 6 as well.
- `CharacterDisplay` has the memory of a `Rom` from `lookup`, but with another builder, `stacked` in `tower.py`, as a row of columns is three times as wide as the picture. All
  the shapes of both displays have to be narrower than 160 cells, so that they can be placed side by side, which `t/pixels.py` checks. There is no room for the loops of
  equal wires between the columns, so their distance from the pulse is one that needs none: `HIGH` is a multiple of both periods, and `left`, `right` and `last` of a `Tower` belong
  together. The outputs go down in placed `Wire`s, as the router takes the shortest way and would close the one of the next column. For the same reason the lowest
  columns are connected first and the pulse last.
- `TickerDisplay` has the same columns without the stages of the address, from another builder of `lookup` (`moment`), as its signal is the pulse. Its `delay` is a whole tick, so
  its `logic()` is the one of a wire, and `check` does not look at the pixels, `t/ticker.py` does. The rounds are counted from the generation 0 and the framework does not
  see them, so all the ways between displays have to be whole rounds. This is why `Y` and `A` of neighbours share a cell, and why `waiting` looks for the `Delay` that makes exactly a tick with the
  straight wire beside it. The loops of 16 places are the only limit for the number of characters there, not the stages as in `Rom`.
- The logic of the memory in `CharacterDisplay` is not used by anything, so it is empty (`Table`). `t/pixels.py` looks at the pixels.
- What a `Memory` gets is written where its loop is at that moment. So a bit that comes `k` periods later, through wires or through gates,
  gets `k` places higher, also in a feedback loop: it does not repeat its bit as a flip-flop does. Its attribute `moving` says
  that, and keeps such a loop out of `Circuit.loop`, as no clock has to wait for it. The simulation has the real times, so it agrees with
  the cells.
- A `Memory` with `write` and a long period makes `check` slow, as the test bench has wires for all the slots. In `t/memory.py`
  such ones run in `bgolly` only.
- A `clocked` definition starts in its idle state, so the electrons on their way to the output are in the diagram too. When one
  is on the port itself, `at` gives the place of the port, as in `Not` for 6.
- Signals closer than the `period` are refused with a `SimulationError`, as nothing says what the
  pattern does then. This is stricter than WireWorld, where some of them work.
- `verify_circuit` compares the cells with the simulation, so it checks both the wiring and the model.
  `verify` compares an element with its `logic()`.
- Electrons of wires are a part of the shape of a circuit, so they are in its diagram. Signals of
  inputs are not: they are added when a pattern or a picture is drawn.
- `Circuit.ground` takes the port out of the shapes of that part, so nothing else has to know about inputs without a wire: no delay is made equal for them, and `logic()` finds the `False` that is there from the start. An element that
  gives only zeros would not do, as its wire would get loops to come in time.
- A circuit placed in another one is frozen, since its shape was taken when it was added. Setting
  `electrons` drops the compiled shape; anything new that changes a circuit has to call `changed()`.
- Each command is for one intention: `run` a circuit, `open` it to look at it, `check` whether it is right, `info` for how large and fast it is, and `export` for files. All of them compile, so there is no command for that alone. A script with its own output
  is a program of Python, and `uv run circuit.py` is enough for it. It compiles only what it uses itself.
- `open` executes a script as `__main__` and compiles its circuits. The other commands do not run the part under `__main__`.
- A circuit with a clock and inputs works only when the signals keep the time of the clock. `check` takes
  multiples of the period then, and starts the inputs in one of them. The period of the
  circuit is a multiple of all the clocks in it.
- `shows` is what one can see on an element, set by its `logic()`. It is no memory, so `Entity.needs` leaves it out, or a lamp would count as an element with a state and change the periods. `Simulation.shows` asks a copy of an element without a clock
  when the last signal is older than the distance of its signals, as nobody calls its `logic()` then. It tells what the signals mean now, and not when a display looks at them or how far the light is.
- The time of `answer` in `wirematrix info` cannot be added up from delays, as a registered element gives its old state in a slot and a carry waits in `Shift` for whole periods. So `Stopped` runs the model and stops its clocks after a tick: the last change after that
  is caused by it, also when it takes longer than to the next tick. What goes on changing without a clock, as a `Memory`, is left out.
- `measure` gives the numbers of `wirematrix info` as an `Info` or a `CircuitInfo`, and the text, JSON and YAML are made of it. The names of its fields are the keys there, so scripts depend on them. A circuit has all the keys each time,
  empty or null when there is no such thing. Mistakes go to the standard error with `--json` and `--yaml`.
- `capacity` and `constant` of an element are set by hand, as nothing else tells them: cells hold as many bits as fit between the signals, a clock has electrons that are no data, and a `Composite` does not know its parts.
  They are the bits that `logic()` keeps from one period to the next one, and not what the cells use for it: a `FlipFlopJK` has 1, with two flip-flops inside. So the flip-flops behind the columns of a `Rom` or of a display do
  not count, only its table. A `Delay` has none, as its signal still belongs to the same slot, and a `Shift` has. `t/info.py` has a list of all the elements of the library, and fails when one is missing there or has a state without bits.
- The neighbours in `wirematrix info` are counted among the cells that `needed` of `verilog.py` finds, so their sum is less than the cells of the size when there are labels or lamps. Wires outside of the ports are not there, so a port at the end of a wire has one neighbour.
- `wirematrix info` takes the technology of a circuit, 4 or 6, from the distance of the signals that come to elements with outputs. What only shines gets them 3 apart from a `Doubler`, and this would hide it. The shape of a `Clock` with `pace` has only the
  pace as its period, so `ticks` of the object tells the real one, and `round` the one of a `Memory`. A `Composite` counts as one element, as its shape does not know what it was made of.
- `check` compiles a circuit once for all periods and engines, as that takes most of its time and the simulation
  works on copies of the elements. An element alone is made anew for each period, so that no state is left.
- Scripts import the files beside them, and many projects have a `circuit.py`. So `_neighbours` in `project.py` takes the modules of other directories out of `sys.modules` before a script
  is loaded, or it would get the one of the project before. Modules of packages stay, as the library may be loaded in this way too.
- `run`, `check`, `info` and `export` import a script. This is why circuits are in variables of the module, or in lists
  there, and why its actions belong under `if __name__ == "__main__"`.
- `open` takes what is in the variables at the end of the script. So a script that puts the result of `choose`
  into the variable of its list is not opened as a whole, while `--name` narrows only what the command does
  after the script. The state of the inputs at that moment is what it draws.

## Flowcharts

- `to_mermaid` takes only what the script says, `connections`, `parts`, `pins` and `labels`. Nothing is compiled for it, so it is fast, and it
  draws a circuit whose wires do not fit yet as well. Only nested circuits have to fit, as `add` compiles them.
- `passes` in the class of an element tells which outputs only have the signal of an input. The arrow then goes from where the
  signal comes from, and an element all of whose outputs are such ones is not drawn, as `Wire` and `Cross`. `CrossAnd` stays, but its `Z` does
  not count as an output, and its `role` makes it an `And` in the diagram, as the crossing is only about wires. Its identifier there and `export` of it alone keep
  the name of the class. `Delay` is a `Wire` that is drawn, as it is there on purpose. The lamps have no `passes`, or they would not be drawn.
- The pins of a nested circuit are not nodes, and the arrows go through its frame.
- `symbol` in the class of an element is its sign in IEC 60617-12, where a negated output is a small triangle or a circle on the line. As a
  text has no place for that, it is a backslash at the end. The name stays next to it, as few people know these signs.
- A label either repeats the name of its element (`ROM`), adds to it (`4` at a `FlipFlopT`), or does both (`HALF ADDER 1`), so neither one alone is
  right for all. `named` compares their words, not letters, as `A` would be a part of `And` then.
- `figure` in the class of an element is its shape in Mermaid. A circle is enough to tell that it is a `Lamp`, and a double one an `Alarm` (`TELLING`), so only its label is
  in it. The circle with a cross, `cross-circ`, would be the lamp of IEC 60617, but Mermaid draws some shapes without their text (`WORDLESS`),
  whatever `label` says, and the lamps show what a bit is worth. The hourglass is one of these, so a clock with a label of its own has the usual
  shape. A `BitSequence` is a parallelogram, `lean-r`, the sign of input and output in flowcharts of programs, with only its label in it as well. Without one it has its name, as the shape is not known as well as the one of a lamp.
- A label with coordinates is there before the wires, and one near something after them. So coordinates close to a wire send it another way: compare the cells with and without such a label.
- A label with coordinates is left out without `of`, as nothing tells what it is about: the nearest element is often another one. `of` does not
  move the label, so the cells and the animations stay as they are. Titles have none.
- The dots go by `step` of an arrow. An element sends its own when all of its signals have come (`waves`), and arrows that close a loop are
  not waited for. The steps are an order only, not generations, and a flip-flop waits for its input there as a gate does.
- `step` needs Mermaid 12.3, and an older one ignores it. The names of arrows, as `e1@-->`, need Mermaid 11.5, or the whole diagram is an error.
  GitHub had 12.4.1 in December 2026: it is in the script of `https://viewscreen.githubusercontent.com/markdown/mermaid`.
- The flowcharts in the READMEs are copies of what `export` gives, and `t/readme.py` fails when they differ. After a change of a circuit or of
  `to_mermaid`, `UPDATE=1 uv run t/readme.py` writes them anew. It fills the blocks that are there, in the order of `EXAMPLES`, so a new
  example needs an empty block of the type `mermaid`, a link to `<Circuit>.svg` below it, and an entry there. Of two circuits that differ only in the period one is enough, as the
  flowcharts are the same.
- The same test keeps `<Circuit>.rle`, to open in Golly without running anything, and `<Circuit>.model.v` in the directory of each example, for the circuits in `EXAMPLES`. The comment in the pattern has a link to
  the directory of the example on GitHub, so a move of an example needs `UPDATE=1`. It is not an `.mc`, as that one has no place for colours and comments. The chips of cells, `.wireworld.v`, are not kept, as some have more than 100000 lines.
- The tests compare the text only. To see whether Mermaid takes it, draw it with `mmdc -i build/Dice.mmd -o build/Dice.png`. The one of Homebrew comes without its browser. The error tells the version, and `npx puppeteer browsers install chrome-headless-shell@<version>` gets it.

## Drawings

- `to_svg` needs the circuit compiled, unlike `to_mermaid`: `Circuit.paths` has the ways of the wires, `corner` the place of the shape in the coordinates of `at`, and `Label.place` where a label is. A `Part` keeps its `orientation`, as the
  coordinates of a nested circuit have to be turned with it.
- The names, labels and what is left out come from `Flowchart`, so an element is called the same in both.
- All wires have the colour `wire` of `Colours`, the copper of the cells, and not one for each signal. The tapes are beige and the lamps yellow. Neither `--colors` nor `WIREMATRIX_COLORS` change the drawing.
- The box of an element has empty corners through which wires go, so all the boxes are drawn before the wires. The names come last.
- A label goes into its element when it fits there, and otherwise it stays where it is among the cells, as there is no wire. What is in a large element, as the title in the empty middle of a `Clock`, moves its name up or down (`_free`). The small
  elements are first, as their labels leave these places then. `_free` also keeps a name away from the edge of another box that lies over most of the element, as the boxes of two elements may overlap where their cells do not.
- The names of all the pins get smaller when two of them are close to each other (`smallest`), or they would be written over each other.
- The names of nested circuits are written last, each at the first place along its frame where it covers no element and as few wires as possible (`Drawing.title`).
- The widths of texts are estimated (`wide`), as nothing here knows the font of the viewer.
- To look at one without a browser: `rsvg-convert build/Add.svg -w 1600 -o build/Add.png`.
- In the READMEs of the examples each flowchart has the drawing of the same circuit below it: the flowchart is the logic, and the drawing is between it and the cells. `t/readme.py` keeps `<Circuit>.svg` for each README that shows it, and
  `UPDATE=1` writes it anew, as the flowcharts. `example/device/inception` has a drawing for each of its circuits and a single flowchart, as only the places of their cells differ.

## Verilog

The format `verilog-wireworld` has the cells:

- `to_verilog` works on a `Variant`, so elements and circuits are the same for it. The module has one instance for each cell and one rule for all of them, so the delays are the ones of the definition.
- A signal on an input is a head in its port cell in the same tick (`signal`), not one tick later. Otherwise each delay would be longer by one, and signals would miss the electrons of the clocks inside.
- Each cell has a wire of its own. With one vector for all the heads a simulator wakes up all the cells at each change, so the time grows with the square of their number: 300 generations of
  `example/device/seven-segment` take 25 seconds in `vvp` then, and 1 with separate wires.
- `lights` of a `Variant` tells what shines: the cell whose signals light it, and the cells that are only there for the eye. These have to be listed, as they touch the wire, so neither this module nor Yosys
  could tell that nothing depends on them. `t/verilog.py` runs each of these elements with and without them, and all the other cells have to stay the same. An element that shines needs a `Light` in each
  of its shapes, or its cells go into the chip and it has no pin.
- `Circuit._lights` collects them from all the parts, also from the ones of a `Composite`, which does not know its parts otherwise. `apart` is the distance of the signals in the circuit, as the pin has to stay 1 from one signal to the next one.
- The names are those of `Simulation.shows`, as both take them from `Circuit.visible`. In a display `name_light` gives the letter of a bar or the number of a pixel. It is not a label, as that would be written into the cells, and not the
  name of the part, as tests find pixels by it.
- What no signal can come to, as a label, is left out (`needed`).
- `t/verilog.py` runs the modules in `iverilog` too, which is `icarus-verilog` in Homebrew.

`docs/silicon/README.md` tells how the cells work. Its `cell.svg` is `netlistsvg` of a cell with two neighbours, written by hand as the synthesis leaves it, and the numbers are from `stat -liberty` of Yosys for `Echo_cell` with each `NEAR`, with
`signal` at 0 as in the middle of a wire. All the cells together have to give about what the whole circuit does.

The format `verilog-model` has the elements. It gives the same as `Simulation`, which `t/verilog_model.py` compares with random signals for the whole library and for each `circuit.py` of the examples:

- A tick is a slot. All the signals of an element meet in the same slot (`Circuit.starts`), so the wires have no delay there, and ticks of different elements belong to different generations. Only a signal that comes back in a loop is late by
  whole periods, and the module `late` has a flip-flop for each of them. This number has to be exact for what is `moving`, as a `Memory`, or the bits come to other places.
- The state at the start comes from the simulation (`Start`), which runs without inputs until the first slot of each element. An idle `Nand` has worked for some periods until then, and what it gave may be in a flip-flop already.
- Signals on the wires at the start, as in `example/sequential/register`, come before the first slot, so the chip has some ticks for them (`lead`), and the inputs wait for so long. What starts later than the chip does is held back by `age`.
- The tick is the common divisor of the clocks inside. An element with a slower one works in each n-th tick. A clock that is faster than all the others, as the one behind a colon, is a constant 1, and `often` says the same of a `Doubler`: without it the tick would be
  twice as fast for a display alone.
- `verilog` in the class of an element is written by hand, and with a state it is a property, as the state of the object is the one after a reset. What has no memory can do without it, as `logic()` is tried out with all the signals. The modules of elements with the same text are
  one module, so a size belongs to the parameters when the ports do not depend on it.
- A crossing is only a wire (`passes`). The displays have a table in place of the memory in loops, as nobody sees the difference, while `Rom` and `SevenSegmentDecoder` look for their word with a pulse as in the cells: their outputs come at the same time as there.

## Pictures of the gates

`docs/gates/gates.py` makes the animations of `docs/gates/README.md` and its list of shapes from the library, and `t/gates.py` fails when they or
the tables of truth differ. After a change of a gate or of `to_gif`, `UPDATE=1 uv run t/gates.py` makes them anew. The tables of truth and the text are written by hand.

- Such an animation shows all the combinations of the inputs side by side, which `export` does not do, as it draws one state of the inputs.
- All the gates are drawn with signals 6 apart, so the picture is the one of the first shape that takes 6. The other shapes are in the list only.
- It starts when the slowest gate has settled (`START`), so it repeats after 6 generations and has no jump. The signals wait on wires of `LONG` cells
  that are not drawn, and these have to be longer than `START` with a round.
- These files are not packed with ImageMagick, as the test compares their bytes.

## Ports

- A port is a single cell. The direction of its wire comes from the edge of the diagram, and the
  tail of an electron is the next cell in that direction, so a two-cell port would add nothing.
- Two elements may share a cell only where both have a port. Everything else is a `CollisionError`.
- A cell inside an element must not touch another element either (`Layout._apart`), or electrons get in with no wire there. A diagram with a cell at its edge
  that is not a port needs a `+` beside it. Two ports may touch, as a wire of two cells joins them. A circuit refuses two of different sources that do (`Circuit._separate`), or signals
  would get across. `Layout` cannot, as it does not know the connections.
- `.` is preferred over a space in diagrams: spaces at the start of all lines are the indentation of the code.
- `Input` and `Output` are both `bool`, with an annotation that `define` reads with `get_type_hints`. So the
  direction of a port is written once, and a letter of the diagram that is not a port of the class is an error.
- `import` writes the source of a class (`write_class`), with the measured table of truth as its `logic()`.

## The test bench

`bench` puts everything into one static picture: electrons of later slots wait on long input wires,
and the ones that left are still on the output wires at the end. A head `i` cells behind the port
passed it `i` generations ago, so one run gives the whole history. This is what lets `bgolly`, which
returns only the final state, do the same check as the built-in simulator. Heads left on the input
wires are echoes from the element and fail the check.

A `clocked` element may have a memory, so each combination comes also after a pause of 4 slots, except in the
sample below. A loop that loses its state later than that is not found.

The number of transitions between combinations of inputs is 4 to the power of the inputs. All of them
are checked up to 4 inputs, and the same sample of 256 slots above that, so a mistake that only some
transitions show can pass there. The time of `Grid.run` depends on the area of
the picture, so a circuit with many inputs and a long period takes much longer than in `bgolly`.

## Streams

- An engine of a `Stream` has a single operation, `go`: to a generation, put signals there, tell which outputs have one. The stream knows all the
  generations in which something is sent or read, so an engine jumps from one to the next one.
- The outputs of a slot come at different times, and those of the next slots in between. So what is read in a generation is kept together with the
  answer it belongs to.
- It goes only up to the generation before the next slot, as an element needs all the signals of a generation at once. The next line is not known
  until it is read, and reading it may take for ever.
- A signal is only a head on the port, without a tail. The port is the end of a wire there, so it has one way to go. `set` of `bgolly` cannot
  make a tail, as it knows only the state 1.
- With `wait` the slots are as many periods apart as the slowest output needs. The clocks inside go on, so a circuit with a memory may give other
  answers than without it.
- `together` keeps the slots of one number next to each other with `wait`, and the pause comes after all of them, or a `SerialAdder` would lose its carry
  between two bits.
- `Words` finds the numbers by the names of the pins alone: bits counted from 0 without a gap, or worth 1, 2, 4 and so on. With `bits` there are no groups,
  so a pin such as `Start` gets its 1 with the first bit.
- `SerialPort` begins with some silence, which starts the engine, so the window of Golly is there before the first message. After each message comes as much silence as its last bit needs, and the next one is asked for only after it,
  so the answer is complete before `send` returns, and no answer is late by a message. `late` has to be given, as a `Shift` has no delay (see there), and a wrong number gives moved bits and no error. It is not called `Port`, as that is
  the one of an element. `send` on a port that is closed, or whose engine has failed, is an error, as the generator behind it would give nothing and the answer would be zeros.
- `alone` puts the pins of a single element on its ports, so nothing has to be routed and the delay is the one of the element. Only a shape with a
  port behind its edge gets wires.
- A watcher of `Stream`, for `--show`, gets `Simulation.shows` when it changes. The model looks once in a period, so a change is told up to a period late. The lights are a debugger, so they go to the standard error: the standard output has only the
  outputs that the circuit defines. Lamps behind wires of different length change one after another, and all these steps are told.
  With `--json` its lines are JSON with the names of `Simulation.shows`, as both streams are read by a program then. The note at the start stays text.
- A light has its label as its name in `Simulation.shows` when no other light in the circuit has the same one. The label of an output does not count, as it is often the one of the lamp on its wire.
- `Simulation.shows` is in the order of the places. The coordinates of a nested circuit begin anywhere, so a pin tells where it stands. This is without its orientation, so the lights of a turned one are in the order of its own drawing.
- What an output gives at another time than the delay says is not seen here. This is the work of `check`.

## Golly

- RLE is the only format parsed here. `bgolly` converts the rest, so `.mc` output needs Golly, and loses the comments.
- The colours in Golly belong to a rule and not to a pattern. An `.rle` may have a rule after its cells, and Golly copies it to its temporary folder, where it looks first. So it also counts for `.mc` files opened later, until Golly is closed, and is
  stronger than a `WireWorld.rule` in the folder of the user. It has to be the whole rule (`RULE` in `colours.py`): with the colours alone `bgolly` refuses the file. A zip file can have a rule as well, but Golly installs that one for good.
- `bgolly` runs patterns for the tests without this rule, so that the one of Golly stays the reference. `t/golly.py` compares both.
- `WIREMATRIX_COLORS` is read by `render_entity` and `Window` only. `to_gif` and `to_png` take what they are given, so the pictures in `docs/gates` do not depend on it, and `t/readme.py` takes it out of the environment.
- `bgolly` reads `.mcl` but writes only `.rle` and `.mc`.
- `bgolly` needs `-a RuleLoader`: the default algorithm knows only two-state rules, and the error is
  a misleading `Cannot read macrocell format`.
- It also needs `-s` with the directory of rules, or it reports `Unknown rule: WireWorld`. Homebrew
  links only the binary, so the rules are looked up next to the target of the link. `BGOLLY` and
  `GOLLY_RULES` override both paths.
- `Session` is a `bgolly` that stays alive between the steps, through `--exec -`: it reads commands (`load`, `step`, `set`, `get`) from its
  input. Its help calls this a testing script and tells nothing more, so another version may not have it, and a cell is read after `load` to
  find out. It writes no end of an answer, so each batch of commands ends with a question about a cell far away. `step` knows no state of
  its own to save, so files need `bgolly()`. `bgolly` answers while it reads, so `run` asks about at most 1000 cells at once, or both sides wait for each other with full pipes.
- `Window` has the same operations in the window of Golly, for `--engine golly`. A copy of `window.lua` is opened there with `open_golly`, which works for scripts as well, also when Golly
  runs already. Lua in Golly has no input to read, so both sides append to a file each and read the one of the other. The script polls, and hands events over to Golly, or
  one could not zoom while it runs.
- The script draws by generations and not by commands, as those stop at each generation in which something is sent or read. The screen is the limit, about 60
  pictures per second at each speed, so faster means more generations between two pictures (`SPEEDS`). These steps are one more than a multiple of 12, as signals 4 or 6 apart
  would seem to stand still or to go backwards with others. When no command comes for a while, the last generations are drawn too, or the picture that stays would be an older one.
- The keys `+`, `-` and space are taken by the script. In Golly they are for its own clock, which does not run then. The speed changes only what one sees, as signals come and go in
  generations. `--speed` is only the one at the start, and an error with other engines.
  In a pause the script goes on saying `alive`, and looks for `quit` among the commands, or the other side could not give up.
- Esc and closing the window raise an error in the script, which it reports. Golly that is killed says nothing, so the script says `alive` every 2 seconds, and after 20 seconds of
  silence it is an error too.
- No test opens a window: `t/stream.py` has a program in the place of Golly that takes the same commands, and `t/window.py` runs `window.lua` itself in `lua`, without Golly, with a clock
  and keys of its own. It is skipped without `lua`. What Golly really does is not tested, so after a change of the script try
  `echo 'Hi | SOS' | uv run talk.py --engine golly` in `example/network/one-wire`.
- `open` writes RLE, which needs no `bgolly`. On macOS it starts the `Golly.app` next to the real
  `bgolly` with `open`, as an application does not take files from its command line when it runs
  already. Elsewhere it is `golly` of the `PATH`. `GOLLY` overrides both, and the tests put a script
  there, so that no window opens.
- Options of `open` come before the script (`require_order`), as the ones after it belong to the script.
- RLE drops the position and the `+` cells. `bgolly_engine` restores the position from the bounding
  box, which is safe because WireWorld never adds or removes a cell of a wire. `import` puts `+`
  around the conductors again.

## Direction

The first phase is a library of simple logic elements (gates) and passive ones (wires, delays). The
final goal is a computer: CPU, memory, I/O and a display. There is no hurry, the way matters more
than the goal.

Not written yet, but the code should not get in the way of it:

- Elements get more complex: comparators, and registers and counters as elements of the library. They keep a state in `self`.
- A router that adds a `Cross` where wires do not fit without it.
- `--show` of `wirematrix run` for the engines with cells. `shows` is only in the model, so they need another way, as the cells in `lights` of the `Variant`.
- An element may bring its own check of whether a circuit makes sense, for example that the delay or
  the skew of its inputs is within the range that it tolerates or requires.
