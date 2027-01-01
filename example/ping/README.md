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
uv run python pong.py --listen 7777 --engine golly --speed 7
```

`pong.py` waits for messages and sends each of them through the circuit. It does not read them from the network itself, as only root may do that, and only on Linux. [socat](http://www.dest-unreach.org/socat/) does this in a
container, and hands them over to port 7777. In another terminal:

```bash
docker build -t wireworld-ping .
docker run -it --rm --name wireworld-ping --sysctl net.ipv4.icmp_echo_ignore_all=1 wireworld-ping
```

The option `--sysctl` turns off the answer of the system, or there would be two of them. Then ping it from a third one:

```bash
docker run --rm alpine ping -c 1 172.17.0.2
```

This is the address that Docker gives to its first container. When there are others, ask for it:

```bash
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' wireworld-ping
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
printf '\x08\0\xe5\xca\x12\x34\0\1' | uv run python pong.py | xxd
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
    classDef data fill:#dafbe1,stroke:#4ac26b,color:#000
    class BitSequence data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Reply pin
```

```bash
uv run wireworld run --open circuit.py
uv run wireworld run --open circuit.py --identifier 0xfefe --sequence 1
```

The second one is the sum from above. The script prints both messages.

The comments in the scripts explain how it is built.
