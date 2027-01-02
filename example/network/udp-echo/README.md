# UDP echo

A circuit that answers real packets of UDP. It gives back whatever one sends to it:

```console
$ docker exec -it wirematrix-udp-echo socat - UDP4:10.7.0.2:7
Hello WireWorld
Hello WireWorld
```

The first line was typed, and the second one came back through the circuit.

![A packet goes around in a loop, and the reply leaves at the right](udp-echo.gif)

This is the echo protocol, and 7 is its port. A reply has the same data, and only the addresses change their places:

```text
        source                 destination            data
packet  10.7.0.1:40000         10.7.0.2:7             Hello
reply   10.7.0.2:7             10.7.0.1:40000         Hello
```

There are two swaps in it: the addresses of 32 bits in the header of IP, and the ports of 16 bits in the header of UDP. Both headers have a checksum too, but the order of what is added does not change a sum. So the
checksums stay as they are.

## A swap in time

The bits come one after another. To swap two words, the second one has to leave before the first one, so it is not enough to cross two wires. The circuit uses a trick that programmers know from variables:

```text
difference            = first xor second
first  xor difference = second
second xor difference = first
```

A shift register holds the first word until the second one comes. Then both are there at the same time, and an XOR makes the difference, bit by bit. It changes the first word, which is just leaving, and a word later, from another
shift register, also the second one.

A flip-flop lets the difference through only at that time. In the rest of the packet nothing is changed, so the data may have any length.

## On a real network

Watch it in the window of Golly, while packets go through it:

```bash
uv run server.py --listen 7777 --engine golly --speed 7
```

The system of a computer keeps the headers to itself, and a program gets only the data. The circuit does this work itself, so it needs whole packets. [socat](http://www.dest-unreach.org/socat/) gets them from a TUN, a network card
that is only a program. In another terminal:

```bash
docker build -t wirematrix-udp-echo .
docker run -it --rm --name wirematrix-udp-echo --cap-add NET_ADMIN --device /dev/net/tun wirematrix-udp-echo
```

In the container there is now a network 10.7.0.0/24, and everything that is sent there comes to the circuit. Send something from a third terminal:

```bash
docker exec -it wirematrix-udp-echo socat - UDP4:10.7.0.2:7
```

Each line is a packet. Ctrl+D ends it with an empty one. The circuit does not know its own address, so 10.7.0.99 answers as well.

With `--speed 10` a short text comes back after one or two seconds, and with 7 after about three. There is a single circuit, so packets that come too fast wait in a row.

Without `--engine golly` there is no window, and the answer comes after some milliseconds. `bgolly` and `wireworld` are the cells of WireWorld too, and the default, `model`, is a simulation without them.

The data may have up to 1472 bytes. More than that goes in several packets, fragments, and these get no answer.

On Linux no container is needed:

```bash
sudo socat TUN:10.7.0.1/24,iff-up,iff-no-pi UDP4-DATAGRAM:127.0.0.1:7777
```

## The circuit

`circuit.py` is the circuit of the picture:

```mermaid
---
title: "UdpEcho"
---
flowchart LR
    BitSequence@{ shape: lean-r, label: "PACKET" }
    Clock("Clock (START)")
    subgraph Echo["Echo"]
        subgraph SwapAddresses["SwapAddresses"]
            Shift("Shift (32)")
            Xor("Xor [=1]")
            FlipFlopRS("FlipFlopRS")
            And("And [#amp;]")
            Shift_2("Shift (32)")
            Or("Or [≥1]")
            Xor_2("Xor [=1]")
        end
        subgraph SwapPorts["SwapPorts"]
            Shift_3("Shift (16)")
            Xor_3("Xor [=1]")
            FlipFlopRS_2("FlipFlopRS")
            And_2("And [#amp;]")
            Shift_4("Shift (16)")
            Or_2("Or [≥1]")
            Xor_4("Xor [=1]")
        end
        Shift_5("Shift (128)")
        Shift_6("Shift (32)")
        Shift_7("Shift (48)")
        Shift_8("Shift (16)")
    end
    Reply(["Reply"])
    Xor_4 e1@--> Reply
    BitSequence e2@--> Shift
    Shift e3@-->|"A"| Xor
    BitSequence e4@-->|"B"| Xor
    Shift_5 e5@-->|"S"| FlipFlopRS
    Shift_6 e6@-->|"R"| FlipFlopRS
    Xor e7@-->|"A"| And
    FlipFlopRS e8@-->|"B"| And
    And e9@--> Shift_2
    Shift_2 e10@-->|"A"| Or
    And e11@-->|"B"| Or
    Or e12@-->|"A"| Xor_2
    Shift e13@-->|"B"| Xor_2
    Xor_2 e14@--> Shift_3
    Shift_3 e15@-->|"A"| Xor_3
    Xor_2 e16@-->|"B"| Xor_3
    Shift_7 e17@-->|"S"| FlipFlopRS_2
    Shift_8 e18@-->|"R"| FlipFlopRS_2
    FlipFlopRS_2 e19@-->|"A"| And_2
    Xor_3 e20@-->|"B"| And_2
    And_2 e21@--> Shift_4
    Shift_4 e22@-->|"A"| Or_2
    And_2 e23@-->|"B"| Or_2
    Or_2 e24@-->|"A"| Xor_4
    Shift_3 e25@-->|"B"| Xor_4
    Clock e26@--> Shift_5
    Shift_5 e27@--> Shift_6
    Shift_6 e28@--> Shift_7
    Shift_7 e29@--> Shift_8
    e1@{ step: 14 }
    e2@{ step: 1 }
    e3@{ step: 2 }
    e4@{ step: 1 }
    e5@{ step: 2 }
    e6@{ step: 3 }
    e7@{ step: 3 }
    e8@{ step: 4 }
    e9@{ step: 5 }
    e10@{ step: 6 }
    e11@{ step: 5 }
    e12@{ step: 7 }
    e13@{ step: 2 }
    e14@{ step: 8 }
    e15@{ step: 9 }
    e16@{ step: 8 }
    e17@{ step: 4 }
    e18@{ step: 5 }
    e19@{ step: 6 }
    e20@{ step: 10 }
    e21@{ step: 11 }
    e22@{ step: 12 }
    e23@{ step: 11 }
    e24@{ step: 13 }
    e25@{ step: 9 }
    e26@{ step: 1 }
    e27@{ step: 2 }
    e28@{ step: 3 }
    e29@{ step: 4 }
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Reply pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of UdpEcho in their places, with the wires between them](UdpEcho.svg)

```bash
uv run wirematrix open circuit.py
uv run wirematrix open circuit.py --client 192.168.1.20:5000 --data WireWrld
```

The script prints both packets. Its loops have room for 8 bytes of data.

The comments in the scripts explain how it is built.
