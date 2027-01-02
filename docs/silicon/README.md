# WireWorld in silicon

A circuit of WireWorld is a drawing that a program brings to life. Nothing stops anybody from building the drawing itself, as a chip on which each cell is a small machine of its own. There is
no program then, and no processor that goes from cell to cell: all the cells take their steps at the same moment.

```bash
uv run wirematrix export circuit.py --format verilog-wireworld
```

This writes such a chip in Verilog, the language from which chips are made.

## One cell

A cell of a wire has three states, and two flip-flops are enough for them:

| State     | `head` | `tail` | Next state                                            |
| --------- | ------ | ------ | ----------------------------------------------------- |
| conductor | 0      | 0      | a head, when one or two neighbours are heads just now |
| head      | 1      | 0      | a tail                                                |
| tail      | 0      | 1      | a conductor                                           |

An empty cell never changes, so it is not there at all: a chip has nothing in that place.

This is the whole rule of WireWorld, as gates:

![Two flip-flops, where head goes into tail, and a few gates in front of head](cell.svg)

- The flip-flop at the left is `tail`. It gets what `head` was, so a tail always follows a head.
- The one at the right is `head`. It gets a 1 when a neighbour is a head, and the cell itself is neither a head nor a tail. This is what keeps an electron from turning back.

The drawing is a cell in the middle of a wire. It has two neighbours, so there can never be too many heads, and an OR is enough. Where wires meet, a cell has up to five neighbours in
[the circuit for ping](../../example/network/ping), and it has to count them: one or two heads light it, and three do not. All the gates of WireWorld live on this difference.

The cells only know their neighbours. What the circuit does is nowhere on the chip but in the way in which the cells are connected.

## All of them together

- **Time.** One clock goes to all the cells, and each tick of it is a generation.
- **The start.** With `reset` each cell takes the state that it has in the drawing. Without that the clocks inside would have no electrons, as nothing but an electron makes another one.
- **Inputs and outputs.** A signal from outside is a head on the first cell of the wire, for one tick. An output is the `head` of the last one.
- **Lights.** A chip does not shine. The rings of a `Lamp` and the bars of a display are there for the eye only, so they are left out, and a pin tells whether the light is on. A diode can be connected there.
- **Labels.** No electron can get to them, so they are left out as well.

## What it costs

These are the gates and flip-flops of a cell in the process of SkyWater with details of 130 nm, without the wires between them:

| Neighbours | Square micrometres | Cells like this in the circuit for ping |
| ---------- | ------------------ | --------------------------------------- |
| 1          | 55                 | 3                                       |
| 2          | 56                 | 1212                                    |
| 3          | 69                 | 82                                      |
| 4          | 83                 | 99                                      |
| 5          | 131                | 17                                      |

The two flip-flops take 40 of them in each one. And the second row tells why this is a strange way to build chips: nearly all the cells are plain wire. In WireWorld a signal goes one cell further in
a generation, so a wire has to remember where each of its electrons is. On a chip a wire is a piece of metal, nearly for free, and a signal is at its other end at once.

A chip for the same circuit that is made of its elements, with `--format verilog-model`, needs about 46 times less room. Both are side by side in [example/network/ping](../../example/network/ping#wireworld-itself-as-a-chip).

The same gates work in WireWorld too. [example/device/inception](../../example/device/inception) has wires made of such cells, without any flip-flop: there a signal on its way is the memory.

## A surface for any circuit

The chip above can do only one thing, as its cells are connected once and for all. In the simulator one can draw a wire wherever one likes. For that each place needs a cell, also an empty one, with all
the eight neighbours, and a way to load its state. Such a cell takes about 219 square micrometres, so a surface of 76 x 93 cells, which is the size of the circuit for ping, would take at least 1.5 square millimetres.

It would be a chip that can become any circuit, by loading a drawing. Such chips exist: an FPGA is one. Its cells are larger and can do more, and the wires between them are made of metal.
