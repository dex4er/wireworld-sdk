# Ping

A circuit that answers a real ping.

```console
$ docker run --rm alpine ping -c 3 172.17.0.2
PING 172.17.0.2 (172.17.0.2): 56 data bytes
64 bytes from 172.17.0.2: seq=0 ttl=64 time=15.686 ms
64 bytes from 172.17.0.2: seq=1 ttl=64 time=9.710 ms
64 bytes from 172.17.0.2: seq=2 ttl=64 time=13.771 ms
```

![A request goes around in a loop, and the reply leaves at the right](ping.gif)

Ping finds out whether another computer is there. It sends a request, and the other side has to send the same message back, with two changes:

```text
          type checksum identifier sequence
request   0800 e5ca     1234       0001
reply     0000 edca     1234       0001
```

- The type 8, a request, becomes 0, a reply.
- The checksum grows by as much as the type has lost.

The rest tells ping which of its requests was answered, and passes through as it is.

## A carry that comes back

The checksum is a sum of all the words of the message, turned over. In this sum a carry that leaves at the top comes back at the bottom:

```text
  f8ff
+ 0800
------
1 00ff
+    1
------
  0100
```

The bits come one after another, the lowest one first, so the lowest bit of the sum would have left long before this carry is known. The circuit adds the 8 twice, one time right after the other. The first time only the
carry counts, and it is just in time for the lowest bit of the second time. For this the message waits in a shift register of 16 bits.

Only 7 of the 65535 checksums need it, so without the second round about one ping in 9000 would get lost.

The circuit does not know how long a message is. More data only takes more time.

## On a real network

Watch it in the window of Golly, while somebody pings it:

```bash
uv run pong.py --listen 7777 --engine golly --speed 7
```

`pong.py` waits for messages and sends each of them through the circuit. It does not read them from the network itself, as only root may do that, and only on Linux. [socat](http://www.dest-unreach.org/socat/) does this in a
container, and hands them over to port 7777. In another terminal:

```bash
docker build -t wirematrix-ping .
docker run -it --rm --name wirematrix-ping --sysctl net.ipv4.icmp_echo_ignore_all=1 wirematrix-ping
```

The option `--sysctl` turns off the answer of the system, or there would be two of them. Then ping it from a third one:

```bash
docker run --rm alpine ping -c 1 172.17.0.2
```

This is the address that Docker gives to its first container. When there are others, ask for it:

```bash
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' wirematrix-ping
```

With `--speed 10` the reply comes in less than a second, so ping can run as usual, with a request each second. At lower speeds it takes longer, about 4 seconds with 7. There is a single circuit, so requests that come too
fast wait in a row, and each reply is later than the one before. Give ping an interval that is long enough:

```bash
docker run --rm alpine ping -i 5 172.17.0.2
```

With `-s 0` a ping has no data and goes through much faster, which is good for a slow look at it.

Without `--engine golly` there is no window, and the answer comes after some milliseconds. `bgolly` and `wireworld` are the cells of WireWorld too, and the default, `model`, is a simulation without them.

On Linux no container is needed. The first line makes the whole computer silent for ping, until it is 0 again:

```bash
sudo sysctl net.ipv4.icmp_echo_ignore_all=1
sudo socat -t 60 -b 65536 IP4-RECVFROM:1,fork,setsockopt-socket=255:1:xfffeffff UDP4:127.0.0.1:7777
```

Without a network, a file is enough:

```bash
printf '\x08\0\xe5\xca\x12\x34\0\1' | uv run pong.py | xxd
```

## The circuit

`circuit.py` is the circuit of the picture, with a request that has no data:

```mermaid
---
title: "Ping"
---
flowchart LR
    BitSequence@{ shape: lean-r, label: "REQUEST" }
    Clock("Clock (START)")
    subgraph Echo["Echo"]
        Shift("Shift (19)")
        Shift_2("Shift (13)")
        Shift_3("Shift (3)")
        Shift_4("Shift (13)")
        FlipFlopRS("FlipFlopRS")
        Shift_5("Shift (16)")
        Multiplexer("Multiplexer [MUX]")
        Or("Or [≥1]")
        SerialAdder("SerialAdder")
        Multiplexer_2("Multiplexer [MUX]")
        Nimply("Nimply")
    end
    Reply(["Reply"])
    Nimply e1@--> Reply
    Clock e2@--> Shift
    Shift e3@--> Shift_2
    Shift_2 e4@--> Shift_3
    Shift_3 e5@--> Shift_4
    Shift_2 e6@-->|"S"| FlipFlopRS
    Shift_4 e7@-->|"R"| FlipFlopRS
    BitSequence e8@--> Shift_5
    BitSequence e9@-->|"A"| Multiplexer
    Shift_5 e10@-->|"B"| Multiplexer
    FlipFlopRS e11@-->|"S"| Multiplexer
    Shift e12@-->|"A"| Or
    Shift_3 e13@-->|"B"| Or
    Multiplexer e14@-->|"A"| SerialAdder
    Or e15@-->|"B"| SerialAdder
    Shift_5 e16@-->|"A"| Multiplexer_2
    SerialAdder e17@-->|"B"| Multiplexer_2
    FlipFlopRS e18@-->|"S"| Multiplexer_2
    Multiplexer_2 e19@-->|"A"| Nimply
    Shift e20@-->|"B"| Nimply
    e1@{ step: 10 }
    e2@{ step: 1 }
    e3@{ step: 2 }
    e4@{ step: 3 }
    e5@{ step: 4 }
    e6@{ step: 3 }
    e7@{ step: 5 }
    e8@{ step: 1 }
    e9@{ step: 1 }
    e10@{ step: 2 }
    e11@{ step: 6 }
    e12@{ step: 2 }
    e13@{ step: 4 }
    e14@{ step: 7 }
    e15@{ step: 5 }
    e16@{ step: 2 }
    e17@{ step: 8 }
    e18@{ step: 6 }
    e19@{ step: 9 }
    e20@{ step: 2 }
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Reply pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Ping in their places, with the wires between them](Ping.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py --identifier 0xfefe --sequence 1
```

The second one is the sum from above. The script prints both messages.

The comments in the scripts explain how it is built.

## The same in Verilog

How large would it be as real electronics? `echo.v` is the same circuit for a chip. It takes the same bits on `A` and `Start`, and gives the same reply on `Y`, 16 bits later. [Yosys](https://yosyshq.net/yosys/) makes gates of it
and counts them:

```bash
yosys -p "read_verilog echo.v; synth_ice40 -top echo; stat"
```

Without Yosys on the computer, `uvx --from yowasp-yosys yowasp-yosys` takes its place.

This is what it reads in the source, before it makes gates of it: the counter at the top right, the shift register below it, and the adder with its carry at the bottom.

![The circuit drawn with the signs of gates](chip/echo.svg)

| Made of                 | Size                                                                 | Bits that it remembers |
| ----------------------- | -------------------------------------------------------------------- | ---------------------- |
| WireWorld, `echo.py`    | 1482 cells, 76x93                                                    | 66                     |
| gates and flip-flops    | 31 gates and 23 flip-flops, about 620 transistors in CMOS            | 23                     |
| FPGA iCE40 of Lattice   | 14 LUTs, 23 flip-flops and 4 carry cells                             | 23                     |
| FPGA 7 series of Xilinx | 6 LUTs, 7 flip-flops, 2 carry blocks and a shift register of 16 bits | 23                     |

The difference in the last column is the time. Both circuits keep 16 bits of the message and a carry. The rest only tells when the checksum is there. In WireWorld long wires do that, as a signal needs time to get through them, and they
are cheap. On a chip a wire takes hardly any time, so each bit that waits needs a flip-flop, and a counter of 6 bits is cheaper.

For a processor it is only three instructions, 11 bytes for an old PC, with the message at `si`:

```asm
mov byte [si], 0        ; the type
add word [si+2], 8      ; the checksum
adc word [si+2], 0      ; and the carry that comes back
```

WebAssembly, the assembler of the browsers, needs 14 instructions and 28 bytes for the same:

```wasm
local.get $si
i32.const 0
i32.store8              ;; the type
local.get $si
local.get $si
i32.load16_u offset=2
i32.const 8
i32.add                 ;; the checksum
local.tee $sum
local.get $sum
i32.const 16
i32.shr_u               ;; the carry
i32.add
i32.store16 offset=2
```

Half of it is there because of the carry and of the stack. An old processor has a flag that keeps the carry for the next instruction, as the flip-flop in `SerialAdder` keeps it for the next bit. WebAssembly has none, as not every processor
has one. So it adds with 32 bits, where the carry is simply the bit 16, and moves it down to the lowest place.

`echo.wat` is this code as a whole program, for [Wasmtime](https://wasmtime.dev):

```bash
printf '\x08\0\xe5\xca\x12\x34\0\1' | wasmtime echo.wat | xxd
```

But both need a whole processor around them, and a memory with all of the message.

## The same as a chip

The last step is the one that a factory needs: where each transistor and each wire is. [LibreLane](https://github.com/librelane/librelane) does that with free tools, here for the process of SkyWater with details of 130 nm. At the left are the cells of
WireWorld, and at the right the same circuit in silicon, about 44 x 33 micrometres, less than the width of a hair:

![Echo in WireWorld beside the chip, with its rows of cells and the wires over them](chip/both.png)

The blue lines and the dotted ones across them bring the power. Between the blue ones are 12 rows of ready gates and flip-flops, and the wires that connect them run above, pink ones up and down and blue ones to the sides. The ends at the
left are `A`, `Start` and `clk`, and the one at the right is `Y`.

The program that made it had the same work as this framework: to find places for the elements, and ways for the wires. Some of its troubles are the same too, and others are not:

- **Signals that come too early.** From one flip-flop straight to the next one a signal is so fast that it could get there before the old bit has been taken. So 22 of the 31 amplifiers on the chip are there only to make signals late, and all 31 together take about a third
  of the room of the cells. In WireWorld wires get loops for that.
- **A clock for all.** All the 23 flip-flops have to hear it at the same moment, so it has a tree of amplifiers of its own, the long cells with many teeth. In WireWorld nobody has to bring it, as all the cells live in the same time.
- **Wires that cross.** There are several layers of metal, so a wire just goes over another one. In the flat world of WireWorld this takes a `Cross`, which is as large as some gates.
- **Power.** It has to come to each transistor. Electrons of WireWorld go on by themselves.

The chip could take a bit every 10 nanoseconds, so a ping without data would be answered in less than a microsecond.

`chip/echo.gds` has all the layers, for [KLayout](https://www.klayout.de). This makes it again, from `echo.v` and the few numbers in `chip/config.json`. It loads some gigabytes, and leaves the result in `chip/runs`:

```bash
docker run --rm -v "$PWD":/work -w /work -e HOME=/tmp ghcr.io/librelane/librelane:3.1.1 librelane chip/config.json
```

The gates and flip-flops in it are from [the library of SkyWater](https://github.com/google/skywater-pdk), under the Apache License 2.0.

## WireWorld itself as a chip

`echo.v` was written by a person who knew what the circuit has to do. The framework can make a chip of the circuit itself, in two ways. These are all the three in the same scale:

![A large square of cells all over, and beside it two small chips](chip/chips.png)

- **`Echo.wireworld.v` is a literal copy of the drawing.** Each cell of the wires is a small machine of its own, with two flip-flops, and all of them follow the same rule. So there is nothing to see on the chip but thousands of the same parts. It does
  not know anything about adding or shifting: electrons go around on it, as in the picture at the top of this page. [WireWorld in silicon](../../../docs/silicon) tells how it works.
- **`Echo.model.v` is the model of the same circuit, converted.** It has the same elements with the same connections, but each one is made as electronics does it: a `Shift` is a row of flip-flops, and a `Multiplexer` a few gates. Wires are only
  metal again.

| Chip               | Size in micrometres | Flip-flops | Wires  | Ticks for a bit |
| ------------------ | ------------------- | ---------- | ------ | --------------- |
| `Echo.wireworld.v` | 425 x 424           | 2826       | 272 mm | 6               |
| `Echo.model.v`     | 69 x 57             | 66         | 3 mm   | 1               |
| `echo.v`, by hand  | 44 x 33             | 23         | 1.3 mm | 1               |

The step from the first one to the second one is the price of WireWorld: its wires have to remember each electron on its way. The step from the second one to the third one is only a better idea. The model waits with long shift registers, as
wires are for free in WireWorld, and `echo.v` counts.

All three answer the same pings. The large one is not quite ready for a factory: in the worst case, hot and with too little voltage, some of its signals rise more slowly than the process allows.
