# WireMatrix

A compiler of logic circuits written in Python to [WireWorld](https://en.wikipedia.org/wiki/Wireworld)
patterns, which run in [Golly](https://golly.sourceforge.io/).

A circuit is made of elements of a library, whose shapes are ASCII art, and of wires, which are
routed for you. Both are checked against their logic in a simulator, and patterns are exchanged with
Golly in both directions.

A circuit is not only something to look at. It can take data from outside and give its answers back while it runs, in the window of Golly or without any window. So a pattern
of WireWorld can be [a function, a part of a pipe in the shell, or a server on a network](#a-circuit-as-a-program).

[![A counter of 8 bits goes from 127 to 128: the carry runs from lamp to lamp](example/sequential/counter/counter.gif)](example/sequential/counter)

This is [a counter of 8 bits](example/sequential/counter) made with it, in the moment when it goes from 127 to 128 and then to 129. Yellow
and blue are the electrons that run along the wires, and the lamps show the number in the binary system.

[![A light runs over eight lamps from the left to the right and back, with a tail behind it](example/device/kitt/kitt.gif)](example/device/kitt)

And this is [the scanner of KITT](example/device/kitt), the car of Knight Rider. A few electrons go around in a loop of wire, and light
one lamp after another on their way there and back.

[![The text HELLO WIREWORLD runs from the right to the left](example/device/ticker/screen.gif)](example/device/ticker)

This is the screen of [a running text](example/device/ticker). Each pixel is a folded wire full of electrons, and the whole text comes to the six letters on
a single wire.

## What WireWorld is

WireWorld is a world of cells on a flat grid, a relative of the Game of Life, which Brian Silverman invented in 1987. A cell is empty, or it is a
piece of wire, or the head or the tail of an electron. In each step, a _generation_, all the cells change at once by the same few rules:

- an empty cell stays empty,
- a head becomes a tail, and a tail becomes wire again,
- a wire becomes a head when one or two of its 8 neighbours are heads.

That is all there is. An electron moves along a wire by one cell in each generation, as the head lights the next cell, and the tail keeps it from going back:

```text
##*@######      # wire
###*@#####      @ head, light yellow in the pictures
####*@####      * tail, blue in the pictures
#####*@###
```

A bit is an electron that comes at its time: 1 when it is there, and 0 when there is none. The words "one or two" in the last rule are what makes a computer possible. A
cell that has three heads around it stays dark, so one signal can stop another one. All the gates are made of that.

### NOT

![Without a signal the electrons of the loop get out, and with one they do not](docs/gates/not.gif)

In the left picture 0 goes in and 1 comes out, and in the right one it is the other way round. A 1 has to come from somewhere when no electron goes in, so there is a loop with
an electron that goes around for ever. In each round it sends a signal to the output. A signal at the input comes to the same place at the same moment. The next cell has
three heads around it then, and nothing gets out.

### AND

![Only two signals at once get through](docs/gates/and.gif)

The inputs are 00, 01, 10 and 11, from the left to the right. The first one is above the gate, and the second one below it. Only the last pair gives a signal.

The signal from below goes two ways, and the short one closes the long one, so alone it stops itself. The signal from above runs through the short way a moment earlier.
A cell that an electron has just left cannot light up again at once, so nothing closes the long way, and the signal gets out.

With these two gates any logic can be built, up to a whole computer. [All the basic gates](docs/gates) are described in the same way. What makes it hard is time: signals work together only
when they come in the same generation, and each wire takes as many generations as it has cells. This project is about that. You say what is connected to what,
and it finds the places and the ways, and makes the wires equally long.

The same cells can also be built as a real chip: [WireWorld in silicon](docs/silicon).

## A circuit as a program

A pattern in Golly usually runs on its own, and one watches it. Here signals can come in while it runs, and the program outside waits for the answer. There are two ways to do this in Golly:

- `--engine golly` opens the window of Golly, and you see your data go through the gates.
- `--engine bgolly` is Golly without a window, headless, for scripts and servers.

Without Golly, `--engine wireworld` runs the same cells in the simulator of this project, only slower. The default, `--engine model`, gives the same answers without any cells.

### In a pipe

The circuit reads the standard input and writes to the standard output, as any other program of the shell. Here two patterns are behind each other, first an AND and then a NOT:

```console
$ cd example/cpu/bitwise
$ echo '12 10' | uv run bitwise.py --engine bgolly and | uv run bitwise.py --engine bgolly not
247
```

`wirematrix run` does this with any element or circuit, without a script for it. `SerialAdder` takes one pair of bits at a time, so it adds numbers of any length:

```console
$ echo '{"A": 1234, "B": 5678}' | uv run wirematrix run SerialAdder --json --bits 16 --engine bgolly
note: A of 16 bits, B of 16 bits -> S of 16 bits, 1 line later, a line is 64 generations
{"S":6912}
```

### As a function

In Python bytes go in and bytes come out, and electrons do the work in between:

```python
from wirematrix import Circuit, SerialPort
from wirematrix.library import Not

circuit = Circuit("Inverter", period=4)
inverter = circuit.add(Not)
circuit.add_input("A") >> inverter.A
inverter.Y >> circuit.add_output("Y")

with SerialPort(circuit, engine="bgolly") as port:
    port.send(b"\x0f\xaa")        # b"\xf0\x55"
```

### On a network

[example/network/ping](example/network/ping) answers a real `ping`, and [example/network/udp-echo](example/network/udp-echo) is a server that sends packets of UDP back. What comes to them is real, the same
as what computers send through the Internet, and the circuit makes the reply, bit by bit. `socat` stands between the network and the circuit. With `--engine golly` you can watch somebody's ping run through the wires.

### More about it

[Simulation](#simulation) tells how to do this in Python, with a list of the examples that talk to you, and [Commands](#commands) has all the options of `wirematrix run`.

## Installation

You need [uv](https://docs.astral.sh/uv/) and Golly (`brew install --cask golly`), whose `bgolly`
is used as the reference simulator and for patterns in other formats than `.rle`.

```bash
uv sync
uv run pyjo-prove -r -j 4 t
```

## Examples

Each example is a project of its own, with a description of the circuit and its flowchart, and most of them have an animation. [The list](example/README.md) has all of them, in an order to read them in:

- [Basic](example/README.md#basic): gates, adders and a multiplexer.
- [Sequential](example/README.md#sequential): flip-flops, registers and counters, which remember something.
- [CPU](example/README.md#cpu): the parts of a processor, up to a program that runs from a memory.
- [Devices](example/README.md#devices): clocks, displays, a die and other things that do something by themselves.
- [Network](example/README.md#network): circuits that answer `ping` and packets of UDP.

## A circuit

[example/basic/xor](example/basic/xor) is a project to start from. Its
[circuit.py](example/basic/xor/circuit.py) is a XOR gate with wires, as here, and with a few additions:

```python
from wirematrix import Circuit, render_entity
from wirematrix.library import Xor

circuit = Circuit("XorWires")
a = circuit.add_input("A")
b = circuit.add_input("B")
xor = circuit.add(Xor)
y = circuit.add_output("Y")

a >> xor.A
b >> xor.B
xor.Y >> y

circuit.add_label("XOR", xor)
circuit.input["A"] = True
render_entity(circuit, "xor.mc")
```

```bash
cd example/basic/xor
uv run circuit.py
uv run wirematrix check circuit.py
```

- Elements find their places when the circuit is compiled, in columns from the inputs to the outputs.
  To give one its place, use `circuit.add(Xor, at=(20, 0))`, the top left corner of its diagram. `y`
  grows downwards, as in Golly. The others are placed around it.
- `orientation` of `add` turns an element: `r0`, `r90`, `r180`, `r270`, or `m0` to `m270` for its
  mirror image.
- An element with several shapes gets the first one that works with the period of its signals. The period comes
  from the clocks and from gates such as `Nand`. Without them, give it when signals come faster than the first
  shape takes: `Circuit("Sum", period=4)`. `circuit.add(Xor, variant=1)` takes a shape by its number, counted from 0. So you can choose another one for the
  same period too, which is smaller, or whose ports are at better sides.
- Pins find their places when the circuit is compiled: inputs on the left and outputs on the right,
  near the ports that they connect to, unless `facing` says `N`, `E`, `S` or `W`. A pin with a place
  of its own, `circuit.add_input("A", at=(0, 0))`, has to be on the edge of the circuit.
- The signals of an element have to come in the same generation, so wires that would be too fast are
  made longer, with loops and corners. If there is no room for them, the error says
  which signal is early and by how much: give the elements `at`, farther apart. A wire takes as many generations as the
  longer of its two distances, horizontal and vertical.
- A circuit can be added to another circuit, as an element. Its shapes are chosen before that, so give it the
  `period` of the other one.
- An output can go to several inputs: `a >> xor.A` and `a >> delay.A` share one wire until they part. An
  input takes one wire only.
- `NAND` and `NOR` are enough for all the other gates: [example/basic/universal](example/basic/universal) makes them, with
  functions that take signals and return a signal.
- A single gate is enough for numbers, when their bits come one after another: [example/cpu/bitwise](example/cpu/bitwise) is a
  filter for the shell that does `and`, `xor` and the others.
- A circuit can answer [a real network](#on-a-network): [example/network/ping](example/network/ping) replies to ping with 12 elements, and `socat` brings the packets to it.
  [example/network/udp-echo](example/network/udp-echo) gives back packets of UDP, with their addresses swapped.
- Each input needs a wire, or the circuit is an error. One that should always be 0 goes to the ground: `circuit.ground(display.B8)`.
- `circuit.logic()` runs the logic alone, without time, from `circuit.input` to `circuit.output`.

Wires do not cross by themselves. Put a `Cross` where two of them have to: the signal of `A` goes on from `Y`, and
the one of `B` from `Z`. [example/basic/half-adder](example/basic/half-adder) needs one.

[example/basic/full-adder](example/basic/full-adder) makes a half adder an element of the project, with `Composite`, and builds a
full adder of two of them, and an adder of 4 bits of four such ones. It also compares it with a full adder of nine `Nor`,
and the adder of 4 bits with one that looks ahead for its carries. Its `calculator.py` adds the digits that you type.

### Loops

The output of a circuit can come back to its input when there is a memory on the way that shows its old state in the period of
a signal, as `FlipFlopD` and `FlipFlopT` do. This one changes with each signal on `C`:

```python
toggle = Circuit("Toggle")
flip_flop, inverter = toggle.add(FlipFlopD), toggle.add(Not)

toggle.add_input("C") >> flip_flop.C
inverter.Y >> flip_flop.D
flip_flop.Q >> inverter.A
flip_flop.Q >> toggle.add_output("Q")
```

The new state needs time to go around the loop, so the signals on `C` cannot come faster than that. `toggle.loop` tells
how many generations they have to be apart, 80 here, and `wirematrix info` tells it. A `Clock` in the circuit that is
faster is a `TimingError`, while for signals from the outside it is up to you.

Give the connection that goes back as the last one, as elements without `at` are placed along the others. With more
than one loop, places usually have to be given. [example/sequential/pseudo-random](example/sequential/pseudo-random) has two of them, and makes
numbers that look random. [example/device/dice](example/device/dice) uses it to roll a die.

[example/sequential/serial-adder](example/sequential/serial-adder) adds two numbers bit by bit, with one full adder and a flip-flop that keeps the
carry. The numbers go around in loops of wire.
[example/cpu/accumulator](example/cpu/accumulator) puts the sum back into its loop, and counts by 3.
[example/device/adding-machine](example/device/adding-machine) does the same more slowly, and shows each sum as a digit.
[example/device/addition](example/device/addition) adds pairs of digits, and shows both of them and the sum side by side.

A loop can also be the whole circuit: in [example/device/kitt](example/device/kitt) a few electrons in a loop make a light that runs
there and back.

[example/device/inception](example/device/inception) is WireWorld in WireWorld: each cell of a small wire is a circuit, and an electron of the small world runs through it, around a loop, to a place where three wires meet, or through a whole gate.

### Labels

A label is a letter or a text of 3x5 letters, made of conductors that touch nothing:

```python
circuit.add_label("A", a)                  # in a free place near a pin, a port or an element
circuit.add_label("XOR", xor)
circuit.add_label("HALF\nADDER", (0, -20))  # with its top left corner there
circuit.add_label("SUM", (40, 10), of=lamp)  # the same, and it is about the lamp
```

It has the characters of ASCII, in the font [3x5](https://ryhon.itch.io/3x5) by Ryhon. The one near a pin or an element comes after the wires, so it does not
change them. The wires go around the one with a place of its own. `of` changes nothing in the cells: it is for a
[flowchart](#files), which has the label at that element or pin then.

### The state at the start

Inputs that are set have an electron in the generation 0. Wires can have electrons too, each one so
many steps after its source:

```python
circuit.input["A"] = True
wire = xor.Y >> y
wire.put(3, 9)
```

An electron on the part that several wires share goes to all of them. The first cell or two after the
place where they part cannot have one, as the wires touch there.

### Simulation

`simulate()` runs the model in Python, without the cells of WireWorld:

```python
simulation = circuit.simulate()
simulation.run(30)                # {"Y": True}, the outputs after 30 generations
simulation.history                # {"Y": [30]}, when each output got an electron

simulation = circuit.simulate()
simulation.send("B", at=20)       # a signal in a later generation
simulation.run_until(Y=True)      # 30, stops when Y gets an electron
simulation.run_until()            # 50, stops at a signal on any output
simulation.run_until(1000)        # None, nothing in the next 1000 generations
```

A number that comes out one bit after another is a word. `start` is the generation in which its first bit went in, and the delay of the output is added for you:

```python
simulation = circuit.simulate()
simulation.word("S", bits=8, period=6, start=96)   # goes forward until all of it is there
```

`simulation.shows` tells what one can see on the lamps and the displays at that moment, which helps to find mistakes. They are there from the left to the right, by their labels, or by their names without one:

```python
simulation = digital_clock("DigitalClock", 21, 37).simulate()
simulation.run(1500)
simulation.shows                  # {"SevenSegment": "2", "SevenSegment-2": "1", "Pixel": True, "Pixel-2": True, "SevenSegment-3": "3", ...}
```

| Element                                             | What it shows                                                 |
| --------------------------------------------------- | ------------------------------------------------------------- |
| `Lamp`, `Bar`, `Pixel`                              | `True` as long as signals come                                |
| `Alarm`                                             | `True` from the first signal on                               |
| `SevenSegment`                                      | the digit, from `"0"` to `"F"`                                |
| `PixelDisplay`, `CharacterDisplay`, `TickerDisplay` | 5 rows with 3 pixels in each, as `((True, False, True), ...)` |

An element of your own can have such an attribute too: `logic()` sets `self.shows`.

This is what the signals say. In the cells one sees it some hundreds of generations later, when the light has filled the display.

`Stream` runs a circuit with signals that come while it works, a dictionary of its inputs each period, and gives the outputs that belong to each of them.
With `engine="wireworld"`, `engine="bgolly"` or `engine="golly"` it is WireWorld in place of the model:

```python
from wirematrix import Stream

stream = Stream(circuit, engine="bgolly", wait=True)
for output in stream.answers({"A": a, "B": b} for a, b in [(True, False), (True, True)]):
    print(output)                 # {"Y": True} and {"Y": False}
```

`SerialPort` is for whole messages. It sends bytes bit after bit, from the lowest one, and gives back what comes out for them:

```python
from wirematrix import SerialPort

with SerialPort(circuit, late=16, engine="golly", speed=7) as port:
    reply = port.send(b"Hello")   # as many bytes
```

The circuit has an input for the data and one output, and may have an input `Start` that gets a signal with the first bit of each message. With other names, tell them: `data="D"`, `start="Begin"`,
`out="Q"`. `late` is how many periods the answer waits in a `Shift`. Between two messages the circuit stands still. [example/network/ping](example/network/ping) and [example/network/udp-echo](example/network/udp-echo) answer a network in this way.

These examples have a script that talks to the circuit in this way, with the keyboard and the screen. Take `--engine golly` to watch it:

| Script                                                                       | You type          | It answers                    |
| ---------------------------------------------------------------------------- | ----------------- | ----------------------------- |
| [cpu/arithmetic/arithmetic.py](example/cpu/arithmetic/arithmetic.py)         | two numbers       | their sum or difference       |
| [cpu/bitwise/bitwise.py](example/cpu/bitwise/bitwise.py)                     | two numbers       | `and`, `xor` or so of them    |
| [basic/full-adder/calculator.py](example/basic/full-adder/calculator.py)     | two digits        | their sum                     |
| [network/one-wire/talk.py](example/network/one-wire/talk.py)                 | four texts        | the same, after a single wire |
| [network/ping/pong.py](example/network/ping/pong.py)                         | a message of ICMP | the reply to it               |
| [network/udp-echo/server.py](example/network/udp-echo/server.py)             | a packet of UDP   | the same data                 |
| [device/dice/throw.py](example/device/dice/throw.py)                         | Enter             | the face of the die           |
| [sequential/pseudo-random/draw.py](example/sequential/pseudo-random/draw.py) | Enter, or a limit | a random number               |
| [cpu/ram/store.py](example/cpu/ram/store.py)                                 | 2=13, or 2        | the number from the cell 2    |
| [device/ticker/news.py](example/device/ticker/news.py)                       | any text          | what has left the row         |

The simulation raises a `SimulationError` when signals come to an element closer than its `period`, or not in time
with the clock that it has inside.

### Files

`render_entity` writes the format of the suffix: `.rle` and `.mc` for Golly, `.png` for a picture, `.gif` for an animation,
`.txt` for the diagram alone, as in a `Shape`, `.mmd` for a flowchart, `.svg` for a plan, and `.wireworld.v` and `.model.v` for a chip.

```python
render_entity(circuit, "xor.rle", source="https://example.com/my-circuits")
render_entity(circuit, "xor.png", generations=12)
render_entity(circuit, "xor.gif", generations=12, until=60, step=2, scale=4)
```

The head of an electron is light yellow, as the light of a bulb, and its tail blue, the other way round than in Golly, so that one sees which way it goes. Take other colors with `colors="head=yellow,tail=#b08000"`, or `--colors` of
`wirematrix export`, for `empty`, `head`, `tail`, `wire`, and `line`, which is between the cells of a picture. The variable `WIREMATRIX_COLORS` in the environment has the ones that you want every time, in the same form.

An `.rle` file has its colors inside, and a comment that tells where it comes from, which Golly shows with the button "information". Golly keeps these colors until you close it, for all patterns of WireWorld.
An `.mc` file has no place for colors, so such a pattern has the ones of Golly. It is smaller when a large circuit has many equal parts.

`.mmd` is a flowchart of [Mermaid](https://mermaid.js.org), which GitHub draws in a
block of code of the type `mermaid`. It shows the elements and what is connected to what, as a schematic of an electronic circuit does.
Wires and crossings are only arrows there, and a circuit in another one is a frame. A `Lamp` is a circle with only its label inside, and an
`Alarm` a double one, a `Clock` an hourglass, and a `Delay` has the shape of one. A `BitSequence` is a parallelogram with its label, as data are in the flowchart of a
program. Lamps are yellow, these data beige, and the inputs and outputs of the circuit light blue.

The gates have their symbols of IEC 60617-12 in square brackets, with a backslash for a negated output: `And [&]`, `Or [≥1]`, `Xor [=1]`,
`Not [1\]`, `Nand [&\]`, `Nor [≥1\]` and `Xnor [=1\]`. A label of an element or a pin is in round ones, as `FlipFlopT (4)`. One that says the name as
well is there alone, as `HALF ADDER 1`, and one that says nothing more than the name is left out. A label with a place of its own counts only when
`of` tells what it is about.

A dot goes along the arrows, step by step, as a signal goes from the inputs and the clocks through the elements. For this Mermaid 12.3
is needed, and an older one, from 11.5 on, shows only the arrows. This is [example/device/message](example/device/message):

```mermaid
---
title: "Message"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    Rom("Rom")
    SevenSegment("SevenSegment")
    FlipFlopT("FlipFlopT (1)")
    And("And [#amp;]")
    FlipFlopT_2("FlipFlopT (2)")
    And_2("And [#amp;]")
    FlipFlopT_3("FlipFlopT (4)")
    FlipFlopT e1@-->|"A0"| Rom
    FlipFlopT_2 e2@-->|"A1"| Rom
    FlipFlopT_3 e3@-->|"A2"| Rom
    Rom e4@-->|"Q0 → B1"| SevenSegment
    Rom e5@-->|"Q1 → B2"| SevenSegment
    Rom e6@-->|"Q2 → B4"| SevenSegment
    Rom e7@-->|"Q3 → B8"| SevenSegment
    Clock e8@--> FlipFlopT
    Clock e9@-->|"A"| And
    FlipFlopT e10@-->|"B"| And
    And e11@--> FlipFlopT_2
    And e12@-->|"A"| And_2
    FlipFlopT_2 e13@-->|"B"| And_2
    And_2 e14@--> FlipFlopT_3
    e1@{ step: 2 }
    e2@{ step: 4 }
    e3@{ step: 6 }
    e4@{ step: 7 }
    e5@{ step: 7 }
    e6@{ step: 7 }
    e7@{ step: 7 }
    e8@{ step: 1 }
    e9@{ step: 1 }
    e10@{ step: 2 }
    e11@{ step: 3 }
    e12@{ step: 3 }
    e13@{ step: 4 }
    e14@{ step: 5 }
```

`.svg` is between the flowchart, which has only the logic, and the cells: a drawing of the same elements where they really are, with the ways that the wires take between them. It grows as large as you like without getting coarse. Here one sees the loops that make a wire as long as another one, and how
far a signal has to go. This is [example/cpu/add](example/cpu/add):

![The tapes, the registers, the adder and the lamps as boxes and circles, and all the wires between them](example/cpu/add/Add.svg)

A signal comes out at a dot and goes into an element at a triangle. Another dot on a wire is a place where it parts. Wires never cross, only within a `Cross`, which has no name, as one sees both ways in it. Displays have their bars or pixels. In a browser,
point at a wire to see what it connects and how many generations it takes.

Two formats are for a chip, in Verilog. Both can be run in a simulator, as [Icarus Verilog](https://steveicarus.github.io/iverilog/), or made into a chip or the contents of
an FPGA, and both have the same inputs, outputs and lights:

- `.wireworld.v` is WireWorld in silicon: each cell is a small circuit of its own, with two flip-flops for its state. A tick of `clk` is a generation.
  [How that works](docs/silicon) is told apart.
- `.model.v` is made of the elements, as a person would draw it: an `Xor` is `A ^ B`, and a `Shift` a shift register. A tick is a period, and wires are only wires. What comes back in
  a loop some periods later gets registers for them.

The echo of [example/network/ping](example/network/ping) needs 2826 flip-flops in the first one and 66 in the second one.

- The inputs and outputs have the names that they have in the circuit. A signal is a 1 for a single tick, and the comment at the top tells how often signals may come.
- A tick with `reset` at 1 brings back the start, with the electrons of the clocks in their places.
- A chip does not shine, so it has a pin for a light in place of each `Lamp`, `Alarm`, bar and pixel: `light_` and the label or the name of the element, as `light_Alarm_2`, and in
  a display also the bar or the pixel, as `light_SevenSegment_A` or `light_CharacterDisplay_D14`. It is 1 as long as signals come, and the one of an `Alarm` stays 1 until `reset`.

An element of your own without a memory needs nothing for `.model.v`, as its `logic()` tells what it does. One that remembers something or shines has to say it in Verilog, in the attribute `verilog`:

```python
from wirematrix.hardware import Hardware, binary, flip_flops

class Toggle:
    ...

    @property
    def verilog(self) -> Hardware:
        return Hardware(["reg kept;", "assign Q = kept;", flip_flops("kept", "kept ^ T")], {"START": binary([self.on])})
```

## An element

The elements that come with the framework are in `wirematrix.library`. What the basic gates are for and how they work is told, with
animations, in [docs/gates](docs/gates).

| Element                           | Ports                                    |                                                                                                                                           |
| --------------------------------- | ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `Xor`                             | `A`, `B` → `Y`                           | exclusive or; larger and slower shapes are there for signals closer than 5 generations                                                    |
| `Xnor`                            | `A`, `B` → `Y`                           | 1 when both are the same, with a clock of 4 or 6 generations inside                                                                       |
| `And`                             | `A`, `B` → `Y`                           | and; larger and slower shapes are there for signals closer than 5 generations                                                             |
| `Nimply`                          | `A`, `B` → `Y`                           | `A` and not `B`, a signal that another one can stop, without a clock inside                                                               |
| `Imply`                           | `A`, `B` → `Y`                           | if `A`, then `B`: not `A`, or `B`, with a clock of 4 or 6 generations inside                                                              |
| `Or`                              | `A`, `B` → `Y`                           | or                                                                                                                                        |
| `Nand`                            | `A`, `B` → `Y`                           | not and, with a clock of 4 or 6 generations inside                                                                                        |
| `Nor`                             | `A`, `B` → `Y`                           | not or, with a clock of 4 or 6 generations inside                                                                                         |
| `Not`                             | `A` → `Y`                                | not, with a clock of 4 or 6 generations inside                                                                                            |
| `FlipFlopRS`                      | `S`, `R` → `Q`                           | a memory of one bit: `S` sets it, `R` clears it, with a signal each 4 or 6 generations while it is set                                    |
| `FlipFlopD`                       | `D`, `C` → `Q`                           | a memory of one bit that takes the one of `D` when a signal comes on `C`, and shows it from the next period on                            |
| `FlipFlopT`                       | `T` → `Q`                                | a memory of one bit that changes with each signal on `T`, and shows the new state from the next period on                                 |
| `FlipFlopJK`                      | `J`, `K` → `Q`                           | a memory of one bit: `J` turns it on, `K` turns it off, and both together change it; `Q` shows the new state from the next period on      |
| `Register(bits)`                  | `D0`…, `W` → `Q0`…                       | keeps a number of 2 to 16 bits, and takes another one with a signal on `W`; the outputs show it from the next period on                   |
| `Counter(bits)`                   | `C`, `R` → `Q0`…, `Carry`                | counts the signals on `C` with 2 to 16 bits, and begins anew after a signal on `R`; `Carry` comes with the 0 after the highest number     |
| `Adder(bits)`                     | `CarryIn`, `A0`…, `B0`… → `S0`…, `Carry` | adds two numbers of 2 to 16 bits, all the bits at once; takes the next ones each 4 or 6 generations                                       |
| `SerialAdder`                     | `A`, `B` → `S`                           | adds two numbers bit by bit, from the lowest one, with a pair of bits each 4 or 6 generations                                             |
| `SerialSubtractor`                | `A`, `B` → `D`                           | subtracts `B` from `A` in the same way; a 1 on `A` alone after the last bits tells that the answer is not below zero                      |
| `SerialComparator`                | `A`, `B`, `Start` → `Greater`, `Equal`   | compares two numbers bit by bit, from the lowest one, which comes with a signal on `Start`; the answer is there after the highest one     |
| `SevenSegmentDecoder`             | `B1`, `B2`, `B4`, `B8` → `A`…`G`         | which bars of a display are lit for a number from 0 to F, looked up every 16 periods                                                      |
| `SevenSegment`                    | `B1`, `B2`, `B4`, `B8` →                 | the same with the bars, a display of one digit                                                                                            |
| `PixelDisplay`                    | `D0`…`D14` →                             | a piece of a screen, 3 x 5 pixels, `D0` at the top left and `D1` next to it                                                               |
| `CharacterDisplay(text)`          | `B1`, `B2`, `B4`, `B8` →                 | shows one of 2 to 16 characters of the text, the one with this number, from 0 on                                                          |
| `TickerDisplay(text)`             | `A` → `Y`                                | one place of a moving text: the moment of a signal on `A` tells the character, and `Y` gives it to the next display 768 generations later |
| `Pixel(rows)`                     | `A` →                                    | a square that is lit as long as signals come                                                                                              |
| `Bar(length, wires)`              | `A` →                                    | a bundle of wires that is lit as long as signals come                                                                                     |
| `Doubler`                         | `A` → `Y`                                | two signals 3 generations apart for each one, for a brighter bar                                                                          |
| `Cross`                           | `A`, `B` → `Y`, `Z`                      | two wires change sides; a large shape made of three `Xor` is there for fast signals                                                       |
| `Multiplexer`                     | `A`, `B`, `S` → `Y`                      | a switch: `A` when `S` is 0, and `B` when it is 1                                                                                         |
| `NotAllEqual`                     | `A`, `B`, `C` → `Y`                      | 1 when one or two of the three are 1, so when they do not agree                                                                           |
| `Demultiplexer`                   | `A`, `S` → `Y`, `Z`                      | a switch the other way round: `A` goes to `Y` when `S` is 0, and to `Z` when it is 1                                                      |
| `Decoder`                         | `E`, `A1`, `A0` → `Y0`…`Y3`              | the signal of `E` comes out on the wire with the number `A1` `A0`, to choose one of four things                                           |
| `PriorityEncoder`                 | `D0`…`D3` → `A1`, `A0`, `V`              | the number of the highest input with a signal, and `V` when there is any, the other way round of `Decoder`                                |
| `CrossAnd`                        | `A`, `B` → `Y`, `Z`                      | `A` goes across the wire of `B` to `Z`, and `Y` is `A` and `B`, for one signal that opens many wires in a row                             |
| `Lamp(n)`                         | `A` → `Y`                                | a wire with a ring beside it, or `n` of them, lit as long as signals come                                                                 |
| `Alarm(n)`                        | `A` → `Y`                                | the same, but it stays lit after the first signal                                                                                         |
| `Delay(n)`                        | `A` → `Y`                                | a signal comes out after `n` generations, `circuit.add(Delay(20), at=(5, 0))`                                                             |
| `Shift(bits, period)`             | `A` → `Y`                                | a shift register: each bit comes out so many periods later, and meets those of a later step                                               |
| `Serializer(bits)`                | `D0`…, `C` → `Q`                         | takes all the bits at once with a signal on `C`, and sends them one in each period, from the lowest one                                   |
| `Deserializer(bits)`              | `D`, `C` → `Q0`…                         | the other way round: collects the bits of `D`, and gives the last ones all at once after a signal on `C`, until the next one              |
| `Clock(n)`                        | → `Y`                                    | a signal every `n` generations, at least 3, `Clock(8, first=2)` starts in the generation 2                                                |
| `BitSequence(data, bits, period)` | → `Q`, `Tap`                             | always the same bits over and over again: a number, bytes, or a list; the data that a circuit has inside                                  |
| `Memory(n, bits, period)`         | `D`, `W` → `Q`, `Tap`                    | a `BitSequence` of the number `n` that can be changed: `write=True` adds `D` and `W`, `tap=20` adds `Tap`                                 |
| `Rom(words, bits)`                | `A0`… → `Q0`…                            | a memory that is only read: the word whose number is on the address inputs, looked up every 16 periods                                    |

`BitSequence(11, bits=5, period=6)` gives a bit every 6 generations, from the lowest one. It also takes bytes, `BitSequence(b"Hi", 16, 6)`, a list of bits, or
numbers with a width, `BitSequence([8, 12, 10], 12, 6, width=4)`. What is left of the round is silent. A `Clock` with the time of a round, `Clock(16 * 6, pace=6)`, tells
where it begins, as [example/network/udp-echo](example/network/udp-echo) does with a packet.

`Memory(11, bits=5, period=6, write=True)` begins with the same bits, and can change them. A
signal on `W` puts the bit of `D` in the place of the one that is on `Q`. Keep `W` for `bits` periods to write the whole number, or to
clear it when `D` is silent. `tap=20` gives the bits once more, 20 generations later. Not every place is possible for it, and the
error tells which ones are.

A `Clock(264)` is a ring of 264 cells. For slow ticks use `Clock(768, pace=6)`: its loop is folded, so it takes less room, and the circuit around it works
with signals 6 generations apart. The time between the ticks has to be a multiple of `pace`.

Wires are made equal for you, so a `Delay` before a gate makes the other input wait as well. When a signal has to meet a later one of the
other input, use `Shift`.

`Rom([3, 5, 2, 7], bits=4)` has 4 words, so the inputs `A0` and `A1` choose one of them, and it comes out on `Q0` to `Q3`. There can be up to
16 words. The address has to be there in each period, as from flip-flops, and the word follows within two rounds of 16 periods and the
delay of the element. For a moment after a change it may be a wrong one. With the inputs as an address, it is also any table of truth:
`Rom([0, 1, 1, 0], bits=1)` is an `Xor`, only much slower. [example/device/message](example/device/message) keeps a word in it, and shows its letters one
after another.

`Serializer(4)` is the way from `Rom` to `SerialAdder`: it takes `D0` to `D3` when a signal comes on `C`, and sends `D0` at once and the
others in the next periods. Leave at least as many periods between two signals on `C` as there are bits, or both numbers are mixed.

`Deserializer(4)` is the way back, from `SerialAdder` to `SevenSegment`: a signal on `C` takes the 4 bits that came on `D` just before it, and `Q0` to `Q3` keep them until the
next one. Give the signal in the period after the highest bit, which may be the one of the first bit of the next number. [example/device/addition](example/device/addition) has three of them.

`SevenSegment` shows the number on its inputs, as [example/device/seven-segment](example/device/seven-segment) does with a counter. Its bits have to
be there in each period, as from flip-flops, and stand still for at least 500 generations, or there is no time to read the digit. For a
moment after a change it may show a wrong one.

`CharacterDisplay('0123456789ABCDEF')` does the same with pixels, and the characters can be any ones of ASCII. It needs more time than a
`SevenSegment`, about 700 generations until a new character is complete. [example/device/text](example/device/text) shows a text with it, one letter after another, and
[example/device/sign](example/device/sign) has a row of them for whole words. They are narrow enough to stand side by side, one every 160 cells. In
[example/device/ticker](example/device/ticker) a text runs along a row of `TickerDisplay`, which needs a single wire for all of them. With
a `PixelDisplay` you light the pixels yourself, for signs that are not in the font.

`Multiplexer` chooses one of two signals. Three of them choose one of four, as in [example/basic/multiplexer](example/basic/multiplexer), which also has
the multiplexers of the textbooks to compare. When numbers come bit by bit, one is enough for numbers of any length: keep `S` for all the bits.

`NotAllEqual` watches over three things that should be the same. It is also the rule of WireWorld for a cell with three neighbours, so [example/device/inception](example/device/inception) has it in a
junction of three wires.

`Demultiplexer` sends one signal one of two ways, and three of them one of four. With multiplexers at the other end, many calls share a single wire, as in
[example/network/one-wire](example/network/one-wire). Keep `A` at 1, and it is a decoder: the signal comes out where `S` tells.

`Decoder` does the same for four ways, with a number of two bits. In [example/cpu/ram](example/cpu/ram) it chooses the cell of a memory that takes a number, and a few multiplexers choose the one that is read. For
more ways, take one `Decoder` for the highest bits, and give each of its outputs to `E` of another one.

`PriorityEncoder` goes from the wires back to a number. Many of them may have a signal, and the highest one wins. Look at `V` first, as the number is 0 for a signal on `D0` and for none at all.
[example/cpu/interrupt](example/cpu/interrupt) has four devices that call a processor in this way.

`SerialComparator` shows the answer until the next `Start`, and a pause changes nothing. `Greater` and `Equal` are both 0 when `A` is less. While the
bits are coming, the answer changes, so take it into flip-flops with the next `Start`, as [example/cpu/comparator](example/cpu/comparator) does. It also has a comparator of 4 bits at once, to compare them.

`Adder(4)` adds `A0` to `A3` and `B0` to `B3`, and `Carry` is the highest bit of the sum. Give it to `CarryIn` of another one for numbers with more bits, and without a use for
it put `CarryIn` on the ground: `circuit.ground(adder.CarryIn)`. The higher bits of the sum come later than the lower ones, but the next numbers need not wait for that. The one of 16 bits takes some seconds
to compile. In [example/cpu/add](example/cpu/add) it stands between two registers and carries out an order of a processor.

`SerialAdder` takes a pair of bits in each period, so it has to be 4 or 6, as in `BitSequence(11, bits=5, period=6)`. Give the numbers one more
bit than they need, a 0: it takes the last carry. A pause counts as a pair of zeros and loses the carry.

`SerialSubtractor` needs one more bit too, but a 1 for `A` and a 0 for `B`. It pays what is still borrowed, and `D` gives the 1 back unless the answer is below zero. A pause changes nothing.
[example/cpu/arithmetic](example/cpu/arithmetic) adds and subtracts with both of them, as a filter for the shell.

`Nand`, `Nor` and `Not` make a signal out of no signal, so they have a clock inside and work in the generations
0, 4, 8 and so on. Send the signals of a circuit with them at multiples of 4, `simulation.send("A", at=8)`.
The wires are made equal to their clocks for you. Without signals on the inputs they give one every 4
generations.

With `Circuit("Sum", period=6)` they have a clock of 6 generations, and signals come at multiples of 6. They
follow each other more slowly, but `Xor`, `And` and `Cross` have their small shapes then, so a circuit with them is much
smaller and its result is ready sooner. The clock of 6 is taken without `period` too, when something in the circuit does not work with 4.

A `FlipFlopRS` is off at the start. After a signal on `S` it sends one on `Q` in each period, until a signal comes on `R`.
When both come together, `R` wins. It works in periods as the gates above do, so its signals come at multiples of 4, or of 6
with `period=6`.

A `FlipFlopD` takes a new bit only with a signal on `C`, the clock, and keeps it until the next one. `Q` still has the old
bit in that period. So several of them with the same clock can pass bits from one to the next, as a shift register.

`Register(4)` is a row of four such flip-flops, with `W` for all of them. `D0` to `D3` have to come together with the signal on `W`, and may be anything the rest of the time.
In the period of that signal the outputs still have the old number, so a register can take the number of another one that gets a new one at the same time. [example/cpu/mov](example/cpu/mov) has two of them.

A `FlipFlopT` is off at the start, and each signal on `T` turns it on or off. `Q` still has the old state in the period of that
signal, so an `And` of `T` and `Q` is the carry to the next digit of a counter.

`Counter(4)` counts from 0 to 15 and then begins anew. `Q0` to `Q3` show the new number from the next period on. To stop at another number, find it with a gate and let the next signal go to `R` as well, which wins over `C`.
[example/sequential/decade-counter](example/sequential/decade-counter) does that with the 9. For more bits give `Carry` to `C` of another one, and without a reset put `R` on the ground: `circuit.ground(counter.R)`.

A `FlipFlopJK` is off at the start. A signal on `J` turns it on, one on `K` turns it off, and both together change it as `T` does. `Q` still has the old state in that
period. [example/sequential/decade-counter](example/sequential/decade-counter) has one to go from 9 to 0.

Each of these flip-flops can be on at the start: `circuit.add(FlipFlopT(on=True))`. So a counter begins with any number, as the time in [example/device/digital-clock](example/device/digital-clock).

Two kinds of lamps are for the eyes. An `Alarm` stays lit: put it on the wires of inputs and outputs, and Golly shows at the end what came in and
what the result is. An electron goes around in the ring of a 1, and the ring of a 0 stays dark. It is never put out,
so it shows a single result, not a row of them. In a large circuit, `circuit.add(Alarm(3))` with more
rings is easier to see. Most circuits in [example](example) have them. Gates
such as `Nand` have signals of their own, also before the first result, so such a lamp after them is always lit.

A `Lamp` goes out by itself, so it shows what is on the wire now. After one signal it is lit for 10 generations
with 1 ring, 29 with 2 and 58 with 3, and signals that follow in each period keep it lit. Use it for what changes, such as the
state of a flip-flop.

The first shape of `Cross` is by Karl Scherer, taken from the
paper on [Wireworld++](https://doi.org/10.25088/ComplexSystems.27.1.19). The shapes of `Xor` and `Nimply` for signals 3 generations apart are by
Michael Greene, and the ones for 4 were made in the same way by Nyles Heise, who has [all of them on a page](http://www.heise.ws/threeticklogic.html),
with the `Cross` for a rhythm of 4. The gates with a loop of 4 beside them are from [the page about 4 generations](http://www.heise.ws/fourticklogic.html), where
the `And` is laid out by Karl Scherer. The first shape of `And` is a faster variation of one from there too, and `Nand` and `Not` are from the collection of
[Jakester](https://jake-ster.itch.io/wireworld), where the small `Demultiplexer` is from as well. The shapes for a clock of 6 are made with
[the AND-NOT gate of Quinapalus](https://www.quinapalus.com/wires5.html). `FlipFlopRS` and `FlipFlopT` for 4 are by
Nyles Heise, and `FlipFlopRS` for 6 is a variation of [the one of Quinapalus](https://www.quinapalus.com/wires7.html).

An element is a class with the types of its ports, its shapes and its logic:

```python
from wirematrix import Input, Output, Shape


class Xor:
    A: Input
    B: Input
    Y: Output

    shapes = [
        Shape(
            """
            ++A++++
            +####++
            +#++##Y
            +####++
            ++B++++
            """,
            delay=4,
            period="5+",
        ),
    ]

    def logic(self) -> None:
        self.Y = self.A != self.B
```

An element can be made of others too. Its shape is a function that returns a circuit with the same ports:

```python
from wirematrix import Circuit, Composite, Input, Output
from wirematrix.library import Nor, Not


def of_nor_and_not() -> Circuit:
    circuit = Circuit("OrOfNorAndNot")
    first, last = circuit.add(Nor), circuit.add(Not)

    circuit.add_input("A") >> first.A
    circuit.add_input("B") >> first.B
    first.Y >> last.A
    last.Y >> circuit.add_output("Y")
    return circuit


class SlowOr:
    A: Input
    B: Input
    Y: Output

    shapes = [Composite(of_nor_and_not)]

    def logic(self) -> None:
        self.Y = self.A or self.B
```

Characters of the diagram:

| Character    | Cell                                 |
| ------------ | ------------------------------------ |
| `.` or space | anything, another element may use it |
| `+`          | has to stay empty                    |
| `#`          | conductor                            |
| `@`          | electron head                        |
| `*`          | electron tail                        |
| any other    | conductor, with a name for a port    |

- A port is the letter of its name in the diagram, and its wire comes from the edge that it is on. For a longer
  name or a cell with an electron give the place, `at={"Carry": (2, 0)}`, from the top left corner, starting
  at 0. For a port in a corner or inside the diagram give the side of its wire, `facing={"A": "N"}`.
- `delay`: generations from the inputs to the output, one number or one for each output, `{"Y": 4}`.
- `registered = True` in the class, next to `shapes`, says that the outputs do not depend on the signals of the same period, so
  that a loop can go through the element. `wirematrix check` compares it with `logic()`.
- `capacity = 1` in the class is how many bits the element remembers, and `constant` how many it has inside that never change, for `wirematrix info`.
- `symbol = "&"` in the class is what a flowchart shows in square brackets next to the name.
- `figure = "lean-r"` in the class is its shape in a flowchart, one of the names that Mermaid has for them.
- `role = "And"` in the class is the name in a flowchart, when the one of the class tells more than the logic, as `CrossAnd`.
- `passes = {"Y": "A"}` in the class says that `Y` is only the other end of the wire of `A`, so a flowchart has an arrow in its place.
- `period`: how many generations apart signals can be, `"5+"` for at least 5, or a range such as `"4-6"`. An element
  with a clock inside has a single number, the period of the clock, and the electrons of the diagram are where
  they have to be when signals are on the inputs.
- `shapes` is a list for different shapes of the same element, with the one to prefer first. Do not add rotations and mirror
  images, they are generated.

## Commands

A file is a script (`.py`) with classes of elements and with circuits in its variables, or in lists there, or the
name of an element of the library, such as `Xor`.

```bash
# Send signals through a circuit, a line of the standard input each period
uv run wirematrix run Xor < bits.txt

# Let a circuit without inputs run by itself, and tell what its lamps and displays show
uv run wirematrix run circuit.py --show

# Open the circuits of a script in Golly, which shows only the last one of several
uv run wirematrix open circuit.py
uv run wirematrix open --name FullAdder circuit.py

# Run elements against their logic, and circuits against their simulation,
# in the built-in simulator of WireWorld and in bgolly
uv run wirematrix check Xor
uv run wirematrix check circuit.py

# Tell how large and how fast they are, and what they are made of, without a check
uv run wirematrix info circuit.py
uv run wirematrix info --json circuit.py

# Write files into build: rle and mc for Golly, png, gif, text, which is the diagram alone, mermaid, a flowchart,
# svg, a plan of the elements and wires, verilog-wireworld, a chip made of cells, or verilog-model, one made of gates and flip-flops
uv run wirematrix export Xor --orientations
uv run wirematrix export circuit.py --colors head=yellow,tail=#b08000
uv run wirematrix export Xor --format text
uv run wirematrix export circuit.py --format png --generations 12
uv run wirematrix export circuit.py --format gif --generations 12 --until 60 --step 2 --scale 4
uv run wirematrix export circuit.py --format mermaid
uv run wirematrix export circuit.py --format svg
uv run wirematrix export circuit.py --format verilog-wireworld
uv run wirematrix export circuit.py --format verilog-model
```

`wirematrix info` tells a few numbers about each element and circuit. These are some of the ones of [example/device/digital-clock](example/device/digital-clock):

```text
DigitalClock
  size        805x521, 31006 cells, 7% full
  neighbours  33 cells with 1, 21181 with 2, 1109 with 3, 1216 with 4, 174 with 5, 11% with 3 or more
  capacity    465 bits, 448 of them constant
  technology  6 generations from one signal to the next one
  clock       a tick each 2016 generations, the time of 336 signals
  answer      SevenSegment 1002, Pixel 1103 generations after a tick at the latest, in the first 8 ticks
  feedback    570 generations in the longest loop, ticks cannot be closer
  circuits    3 nested: Units, Tens, Hours
  elements    55, with 23577 cells
  wires       113, with 7112 cells
```

The neighbours tell how complex the pattern is. In a wire each cell has two others around it, and the end of a wire has one. Three or more are only in gates, in
crossings and where wires part. Labels and the cells that only shine do not count.
The capacity is what the circuit remembers, whether the bits are 0 or 1 just now: a flip-flop has one, and a loop of a `Memory` as many as fit into it. The constant ones are
data that never change, as the shapes of the digits here or a `BitSequence`. Clocks do not count, nor signals that are only on their way.
The technology is the distance of signals for which the gates are made, mostly 4 or 6. An element that is made of others, as a `SevenSegment`, counts as one.
The answer is there when nothing changes any more: on the last output after signals on the inputs, or, in a circuit that runs by itself, on the displays, the lamps and the outputs after a tick of its clock. A rare change, as the one at midnight, may take longer
than the first ticks tell. The light in the displays comes on top of it.

With `--json` the same numbers are a line of JSON for each circuit and for each shape of an element, and with `--yaml` a document of YAML, for scripts that compare them:

```console
$ uv run wirematrix info --json Xor | yq -pj -oy -N '.size.cells'
14
34
54
21
```

In Python they are in the fields of `measure(circuit)` from `wirematrix.info`.

A script is a program of its own as well, and `uv run circuit.py` shows what it prints. What comes after the script in `open` are arguments of its own. With `choose`, a script makes only the circuits that they name,
and all of them without any:

```python
circuits = [half_adder("HalfAdder"), half_adder("HalfAdderFor4", period=4)]

if __name__ == "__main__":
    circuits = choose(circuits, sys.argv[1:])
```

```bash
uv run wirematrix open circuit.py HalfAdderFor4
```

A script can take the numbers for its circuit in the same way, with `Pyjo.GetOpt`. The circuit that is in the variable at
the end is the one that `open` shows:

```python
circuit = accumulator("Accumulator", STEP)

if __name__ == "__main__":
    opts = GetOpt().option("step=i", default=STEP).parse()
    if not opts:
        raise SystemExit("Usage: circuit.py [--step <number>]")
    circuit = accumulator("Accumulator", opts.step)
```

```bash
uv run wirematrix open circuit.py --step 5
```

`run` makes a filter of a circuit. Each line has a digit for each input, 0 or 1, and gives a line with the outputs. This adds
6 and 3, from the lowest bit on:

```console
$ printf '01\n11\n10\n00\n' | uv run wirematrix run SerialAdder
note: A B -> S, 11 lines later, a line is 4 generations
1
0
0
1
```

The lines follow each other in the wires, so an answer comes out when some more lines have gone in, or at the end of the input. The
note tells how many, and the order of the digits.

With `--json` the lines are objects with numbers. `A0`, `A1` and so on are the bits of a number `A`, and what is left out has no signals:

```console
$ echo '{"A": 7, "B": 5}' | uv run wirematrix run example/basic/full-adder/four_bits.py --name Adder --json
note: CarryIn, A of 4 bits, B of 4 bits -> S of 4 bits, Carry, 197 lines later, a line is 5 generations
{"S":12,"Carry":0}
```

Other circuits take a number bit after bit on a single wire. `--bits` tells how many of them there are, and a line takes as many periods then. There has
to be room for the result as well, or the last carry gets into the next sum:

```console
$ echo '{"A": 1234, "B": 5678}' | uv run wirematrix run SerialAdder --json --bits 16
note: A of 16 bits, B of 16 bits -> S of 16 bits, 1 line later, a line is 64 generations
{"S":6912}
```

- `--engine` chooses what runs the circuit: `model`, which has no cells, or the cells of WireWorld, in the simulator of this project, `wireworld`, or in `bgolly`.
  All of them give the same. `golly` does it in the window of Golly, where you can watch your signals go through the circuit, about 100 generations per
  second. You can zoom and scroll meanwhile.
- `--wait` takes the next line only when the answer to the one before is there, to type the lines by hand or to talk with
  another program. The bits of a number still follow each other without a pause.
- `--period` sets the generations between the lines, the shortest that works without it.
- `--name` chooses one of several circuits of a script.
- `--rate` sets how many generations a second has at most.
- `--show` is for looking inside, see below.
- `--until` is the last generation for a circuit without inputs, such as a counter. It reads no lines and runs by itself, until Ctrl+C without this option.

`--show` writes what the lamps and the displays show to the standard error, with the generation, each time that it changes. The answers are still alone on the standard output. So the clock with seconds can run in the terminal, and with 1920 generations per second its seconds are real ones. It starts at 21:37:00, the time in the variable of the script:

```console
$ uv run wirematrix run --show --rate 1920 example/device/digital-clock/seconds.py
note: SecondsClock by itself -> no outputs, a line is 6 generations
       0  SevenSegment 0 0 0 0 0 0, Pixel ○ ○ ○ ○
...
    4590  SevenSegment 2 1 3 7 0 1, Pixel ○ ○ ○ ○
    5112  SevenSegment 2 1 3 7 0 1, Pixel ● ○ ● ○
```

Pictures of pixels are below the line, as the text of [example/device/ticker](example/device/ticker). Only the engine `model` knows what the lights show.

With `--json` these lines are JSON as well, with the names of `simulation.shows`. A lamp is `true` or `false`, and a picture has a row for each of its 5 rows of pixels:

```console
$ uv run wirematrix run --show --json example/device/adding-machine/circuit.py 2>&1 >/dev/null | grep '^{'
{"time":0,"shows":{"SevenSegment":"0"}}
{"time":1122,"shows":{"SevenSegment":"8"}}
{"time":1128,"shows":{"SevenSegment":"C"}}
{"time":1134,"shows":{"SevenSegment":"6"}}
{"time":1140,"shows":{"SevenSegment":"3"}}
...
```

This is what the signals mean at that moment. Here the bits of the 3 come into a register one after another, so other numbers are on the wires for a few periods. They never light up, as the display does not look at them in the meantime.

These keys work in the window of Golly, for the scripts of the examples as well. The speeds go from 1 to 10. It starts with 5, or with another one: `--speed 8`.

| Key   | What it does                                                               |
| ----- | -------------------------------------------------------------------------- |
| `+`   | faster, up to some thousands of generations per second                     |
| `-`   | slower, down to 2 or 3 generations per second, to follow a single electron |
| space | a pause, and the same key goes on                                          |
| Esc   | stops it, as closing the window does                                       |

The answers are the same at each speed.

A clock inside a circuit goes on between the lines. So with `--wait`, or with a longer `--period`, a circuit with a memory
gets periods without signals after each line. A `FlipFlopD` keeps its bit then, but a `SerialAdder` forgets the carry. A `Rom`, and a `SevenSegmentDecoder`, which is made of one, looks at its
inputs once in 16 periods only, so the same line has to come many times until the answer changes.

To make an element of a pattern from Golly, print it first and find the ports. The one below
comes with Golly, in `Patterns/WireWorld`:

```bash
uv run wirematrix import gate-XOR.mcl
uv run wirematrix import gate-XOR.mcl --crop 0,3,5,7
```

Then name the ports. The delay, the period and the truth table are measured, and the class is
written with them:

```bash
uv run wirematrix import gate-XOR.mcl --crop 0,3,5,7 --name Gate -o gate.py \
  --in A=1,0 --in B=1,4 --out Y=5,2
```

Give `--delay` and `--period`, such as `5+`, for an element that keeps a state, as they cannot be measured, and
`--keep-electrons` for one that needs its electrons, such as a clock.

## Python

```python
from wirematrix import Entity, render_entity
from wirematrix.library import Xor

e = Entity(Xor)
e.input["A"] = True
e.logic()
print(e.output["Y"])  # True
render_entity(e, "xor.rle")  # with an electron on A
```

## Copyright and license

Copyright (C) 2026-2027, Piotr Roszatycki <piotr.roszatycki@gmail.com>.

This program is free software, you can redistribute it and/or modify it under the terms of the
[Artistic License version 2.0](LICENSE).
