# Examples

Each of them is a project of its own, with a description of the circuit and its flowchart, most of them with an animation as well, and with a script to run, `circuit.py` in nearly all:

```bash
cd example/basic/xor
uv run wirematrix open circuit.py
```

The order is the one to read them in, as each group needs only what is in the ones before it. The last two can be read in any order.

## Basic

Gates and what is made of them. None of these circuits needs a memory: the same inputs always give the same outputs.

| Example                          | What it is                                                            |
| -------------------------------- | --------------------------------------------------------------------- |
| [xor](basic/xor)                 | A single gate with wires. Start here, also with a project of your own |
| [universal](basic/universal)     | All the gates made of `NAND` alone, and of `NOR` alone                |
| [half-adder](basic/half-adder)   | Adds two bits, with two wires that cross                              |
| [full-adder](basic/full-adder)   | Adds two bits and a carry, and four of them add numbers               |
| [multiplexer](basic/multiplexer) | Chooses one of four signals                                           |

## Sequential

Circuits that remember something, so what they do depends on what has been before: flip-flops, and the counters and registers made of them.

| Example                                     | What it is                                                           |
| ------------------------------------------- | -------------------------------------------------------------------- |
| [flip-flop](sequential/flip-flop)           | Keeps one bit                                                        |
| [register](sequential/register)             | Keeps a number of 4 bits, and takes a new one when the clock says so |
| [counter](sequential/counter)               | Counts to 255 and shows the number on 8 lamps                        |
| [decade-counter](sequential/decade-counter) | Counts from 0 to 9, in two ways                                      |
| [serial-adder](sequential/serial-adder)     | Adds numbers bit by bit, with a single full adder and one flip-flop  |
| [pseudo-random](sequential/pseudo-random)   | Makes numbers that look random                                       |

## CPU

The parts of a processor, and the first ones that work together. The last example takes its orders from a memory.

| Example                        | What it is                                                                    |
| ------------------------------ | ----------------------------------------------------------------------------- |
| [bitwise](cpu/bitwise)         | `and`, `or`, `xor` and the others for whole numbers, with a single gate       |
| [arithmetic](cpu/arithmetic)   | Adds and subtracts numbers                                                    |
| [comparator](cpu/comparator)   | Tells which of two numbers is larger                                          |
| [accumulator](cpu/accumulator) | Keeps a sum, and adds another number to it again and again                    |
| [interrupt](cpu/interrupt)     | Four devices call the processor, and the one with the highest number is heard |
| [ram](cpu/ram)                 | A memory of four numbers, to write and to read                                |
| [mov](cpu/mov)                 | Two registers, and a number that goes from one to the other on an order       |
| [add](cpu/add)                 | Two registers and an adder, and an order that adds one of them to the other   |
| [program](cpu/program)         | The same registers with a program in a memory, which a counter goes through   |

## Devices

Whole things that do something by themselves, most of them with a display.

| Example                                 | What it is                                                                   |
| --------------------------------------- | ---------------------------------------------------------------------------- |
| [kitt](device/kitt)                     | A light that runs there and back over 8 lamps, as in the car of Knight Rider |
| [seven-segment](device/seven-segment)   | A display of seven bars that shows digits                                    |
| [message](device/message)               | A word on such a display, one letter after another                           |
| [text](device/text)                     | A text on a display of pixels, one letter after another                      |
| [sign](device/sign)                     | A row of letters with two words that take turns, as above the door of a shop |
| [ticker](device/ticker)                 | A text that runs along a row of displays, as the news on a building          |
| [dice](device/dice)                     | A die that rolls and stops                                                   |
| [adding-machine](device/adding-machine) | Adds a number to the sum again and again, and shows each sum                 |
| [addition](device/addition)             | Two digits and their sum on three displays, as on a pocket calculator        |
| [digital-clock](device/digital-clock)   | Hours and minutes, and another one with seconds                              |
| [inception](device/inception)           | WireWorld in WireWorld: each cell of a small world is a circuit              |

## Network

Data that come from somewhere else.

| Example                      | What it is                                                      |
| ---------------------------- | --------------------------------------------------------------- |
| [one-wire](network/one-wire) | Four messages at the same time through a single wire            |
| [udp-echo](network/udp-echo) | A server that sends packets of UDP back to where they come from |
| [ping](network/ping)         | Answers a real `ping`                                           |

Some of them also have a script that takes what you type, or what comes through a pipe. [The list of these](../README.md#simulation) is in the README of the framework.
