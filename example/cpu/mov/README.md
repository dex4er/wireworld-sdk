# MOV

A number goes into one register, and from there to another one. This is the simplest order of a processor.

![Numbers come from six tapes into the register A, and now and then the register B takes the number of A](mov.gif)

A processor keeps what it works on in registers, and `MOV` brings a number to one of them. The target comes first, as Intel writes it:

| Order      | What happens                                             |
| ---------- | -------------------------------------------------------- |
| `MOV A,12` | The number 12, which is a part of the order, goes into A |
| `MOV B,A`  | The number of A goes into B, and A has it still          |

In spite of its name nothing is moved. The outputs of A are connected to the inputs of B all the time, so the number of A is always there, on the wires between them. B does not care, until a signal
comes on its input `W`, for "write". Then it takes what is there at this moment. This signal is the whole order.

So an order is a few signals on a few wires. This is the machine code of this little processor, with one tape for each wire:

| Order | 1         | 2         | 3          | 4         | 5         | 6          | 7         | 8         |
| ----- | --------- | --------- | ---------- | --------- | --------- | ---------- | --------- | --------- |
|       | `MOV A,5` | `MOV B,A` | `MOV A,12` | `MOV A,3` | `MOV B,A` | `MOV A,10` | `MOV B,A` | `MOV A,0` |
| `WB`  | 0         | 1         | 0          | 0         | 1         | 0          | 1         | 0         |
| `WA`  | 1         | 0         | 1          | 1         | 0         | 1          | 0         | 1         |
| `D3`  | 0         | 0         | 1          | 0         | 0         | 1          | 0         | 0         |
| `D2`  | 1         | 0         | 1          | 0         | 0         | 0          | 0         | 0         |
| `D1`  | 0         | 0         | 0          | 1         | 0         | 1          | 0         | 0         |
| `D0`  | 1         | 0         | 0          | 1         | 0         | 0          | 0         | 0         |
| A     | 5         | 5         | 12         | 3         | 3         | 10         | 10        | 0         |
| B     | 0         | 5         | 5          | 5         | 3         | 3          | 10        | 10        |

B never gets to know about the 12, as nobody tells it to look while A has it. On the lamps you see the numbers change one after another, in the order of this table.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Mov"
---
flowchart LR
    BitSequence@{ shape: lean-r, label: "WB" }
    BitSequence_2@{ shape: lean-r, label: "WA" }
    BitSequence_3@{ shape: lean-r, label: "D3" }
    BitSequence_4@{ shape: lean-r, label: "D2" }
    BitSequence_5@{ shape: lean-r, label: "D1" }
    BitSequence_6@{ shape: lean-r, label: "D0" }
    Register("Register (A)")
    Register_2("Register (B)")
    Lamp@{ shape: circle, label: "A3" }
    Lamp_2@{ shape: circle, label: "A2" }
    Lamp_3@{ shape: circle, label: "A1" }
    Lamp_4@{ shape: circle, label: "A0" }
    Lamp_5@{ shape: circle, label: "B3" }
    Lamp_6@{ shape: circle, label: "B2" }
    Lamp_7@{ shape: circle, label: "B1" }
    Lamp_8@{ shape: circle, label: "B0" }
    Q3(["Q3"])
    Q2(["Q2"])
    Q1(["Q1"])
    Q0(["Q0"])
    Lamp_5 e1@--> Q3
    Lamp_6 e2@--> Q2
    Lamp_7 e3@--> Q1
    Lamp_8 e4@--> Q0
    BitSequence_2 e5@-->|"W"| Register
    BitSequence_6 e6@-->|"D0"| Register
    BitSequence_5 e7@-->|"D1"| Register
    BitSequence_4 e8@-->|"D2"| Register
    BitSequence_3 e9@-->|"D3"| Register
    BitSequence e10@-->|"W"| Register_2
    Lamp_4 e11@-->|"D0"| Register_2
    Lamp_3 e12@-->|"D1"| Register_2
    Lamp_2 e13@-->|"D2"| Register_2
    Lamp e14@-->|"D3"| Register_2
    Register e15@-->|"Q3 →"| Lamp
    Register e16@-->|"Q2 →"| Lamp_2
    Register e17@-->|"Q1 →"| Lamp_3
    Register e18@-->|"Q0 →"| Lamp_4
    Register_2 e19@-->|"Q3 →"| Lamp_5
    Register_2 e20@-->|"Q2 →"| Lamp_6
    Register_2 e21@-->|"Q1 →"| Lamp_7
    Register_2 e22@-->|"Q0 →"| Lamp_8
    e1@{ step: 5 }
    e2@{ step: 5 }
    e3@{ step: 5 }
    e4@{ step: 5 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 1 }
    e8@{ step: 1 }
    e9@{ step: 1 }
    e10@{ step: 1 }
    e11@{ step: 3 }
    e12@{ step: 3 }
    e13@{ step: 3 }
    e14@{ step: 3 }
    e15@{ step: 2 }
    e16@{ step: 2 }
    e17@{ step: 2 }
    e18@{ step: 2 }
    e19@{ step: 4 }
    e20@{ step: 4 }
    e21@{ step: 4 }
    e22@{ step: 4 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5,Lamp_6,Lamp_7,Lamp_8 lamp
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2,BitSequence_3,BitSequence_4,BitSequence_5,BitSequence_6 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Q3,Q2,Q1,Q0 pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Mov in their places, with the wires between them](Mov.svg)

```bash
uv run circuit.py
uv run wirematrix open circuit.py
uv run circuit.py --program 'MOV A,7; MOV B,A; MOV A,1'
```

The script prints the orders, and what B gives after each of them:

```text
MOV A,5   B = 0
MOV B,A   B = 5
MOV A,12  B = 5
MOV A,3   B = 5
MOV B,A   B = 3
MOV A,10  B = 3
MOV B,A   B = 10
MOV A,0   B = 10
```

`--program` is another list, with at most 8 orders and numbers from 0 to 15. The last one is repeated until the tapes are full.

## What a register does

The signals on the wires `D` are gone after a moment, and the lamps are lit long after that. This is what a register is for. Each of its bits is a flip-flop, which goes on giving signals for as long as
it has a 1. On the way to B you see them as a row of electrons.

`W` has to come to all the bits, and crosses the wire of each of them but the last one. A crossing takes time in WireWorld, so the bits stand on stairs: each next one is farther from the tapes, and
its number needs more time as well. So both come together.

For one period after the signal on `W` a register still shows its old number. This is why two registers can take their numbers at the same time. With a signal on `WA` and `WB` together B would get
what A has had until then, and not the new number.

## What is missing to a processor

- There is one way only, from A to B. With more registers, a multiplexer before each of them would choose where its number comes from.
- Nothing is calculated. An adder between the two registers is enough for that, and [the next example](../add) has one.
- The tapes go around and cannot be changed by what happens. A real program is in a memory, and a register tells which order is the next one. A jump is then a `MOV` to this register. [The example after it](../program) has such a memory.

The comments in `circuit.py` explain how it is built, and the ones of `Register` in the library how a register works. [The other example of a register](../../sequential/register) is made of flip-flops and crossings by hand.
