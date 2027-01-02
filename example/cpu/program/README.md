# A program in a memory

A counter says which order is next, a memory gives the order, and two registers do it. This is how a processor works, with nothing around it that could be left out.

![The counter at the top goes from order to order, the memory shows each of them on seven lamps, and the registers at the right take their numbers](program.gif)

[The example with `MOV`](../mov) has the same two registers, but its orders come from tapes that go around, and nothing can change their way. Here they are in a memory, and the program can go back to its beginning.

## An order is a word

| Order      | What happens                                    | `JMP` | `WB` | `WA` | `D`  |
| ---------- | ----------------------------------------------- | ----- | ---- | ---- | ---- |
| `MOV A,12` | The number 12 goes into the register A          | 0     | 0    | 1    | 1100 |
| `MOV B,A`  | The number of A goes into B, and A has it still | 0     | 1    | 0    | 0000 |
| `JMP 0`    | The next order is the first one                 | 1     | 0    | 0    | 0000 |
| `NOP`      | Nothing happens                                 | 0     | 0    | 0    | 0000 |

The seven bits are the machine code of this processor. Nobody reads them and understands what they mean: each bit is a wire that goes to one place. `WA` and `WB` go to the inputs "write" of both registers, and the
four bits of `D` to the inputs for a number. `JMP` goes back to the counter. So `MOV A,12` is nothing but a signal on `WA`, while 12 is on the other wires.

`NOP` is what remains when no wire has a signal. It is not made of anything.

This is the program in the memory:

| Address | Order      | Word      | A   | B   |
| ------- | ---------- | --------- | --- | --- |
| 0       | `MOV A,5`  | `0010101` | 5   | 0   |
| 1       | `MOV B,A`  | `0100000` | 5   | 5   |
| 2       | `MOV A,12` | `0011100` | 12  | 5   |
| 3       | `MOV A,3`  | `0010011` | 3   | 5   |
| 4       | `MOV B,A`  | `0100000` | 3   | 3   |
| 5       | `JMP 0`    | `1000000` | 3   | 3   |
| 6       | `NOP`      | `0000000` |     |     |
| 7       | `NOP`      | `0000000` |     |     |

The last two are never done, as the jump comes before them.

## From order to order

The counter is called the program counter, and the number in it is the address of the order that is done now. Three things follow each other, and then all begins again:

1. **The address.** A tick of the clock sends the counter to the next number.
2. **The order.** The memory finds the word with this number. It takes the most time here, as in a real computer, where a processor is much faster than its memory.
3. **The work.** The registers that are told to write take their numbers.

A jump needs only one gate. When the order has the bit `JMP`, the gate is open, and the next tick comes to the input `R` of the counter as well, for "reset". There is no exception in the circuit for it: the counter goes to 0 instead of to the next number, and the
memory does not know why.

With the jump the program goes around for ever. Without one it does too, as after 7 the counter comes to 0 by itself.

```mermaid
---
title: "Program"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    Counter("Counter [CTR3]")
    Delay@{ shape: delay, label: "Delay" }
    Delay_2@{ shape: delay, label: "Delay" }
    Rom("Rom")
    Shift("Shift")
    And("And [#amp;] (JUMP)")
    Register("Register (A)")
    Register_2("Register (B)")
    Lamp@{ shape: circle, label: "P0" }
    Lamp_2@{ shape: circle, label: "P1" }
    Lamp_3@{ shape: circle, label: "P2" }
    Lamp_4@{ shape: circle, label: "D0" }
    Lamp_5@{ shape: circle, label: "D1" }
    Lamp_6@{ shape: circle, label: "D2" }
    Lamp_7@{ shape: circle, label: "D3" }
    Lamp_8@{ shape: circle, label: "WA" }
    Lamp_9@{ shape: circle, label: "WB" }
    Lamp_10@{ shape: circle, label: "JMP" }
    Lamp_11@{ shape: circle, label: "A3" }
    Lamp_12@{ shape: circle, label: "A2" }
    Lamp_13@{ shape: circle, label: "A1" }
    Lamp_14@{ shape: circle, label: "A0" }
    Lamp_15@{ shape: circle, label: "B3" }
    Lamp_16@{ shape: circle, label: "B2" }
    Lamp_17@{ shape: circle, label: "B1" }
    Lamp_18@{ shape: circle, label: "B0" }
    Q3(["Q3"])
    Q2(["Q2"])
    Q1(["Q1"])
    Q0(["Q0"])
    Lamp_15 e1@--> Q3
    Lamp_16 e2@--> Q2
    Lamp_17 e3@--> Q1
    Lamp_18 e4@--> Q0
    Clock e5@-->|"C"| Counter
    And e6@-->|"R"| Counter
    Counter e7@-->|"Q0 →"| Delay
    Counter e8@-->|"Q1 →"| Delay_2
    Lamp e9@-->|"A0"| Rom
    Lamp_2 e10@-->|"A1"| Rom
    Lamp_3 e11@-->|"A2"| Rom
    Lamp_10 e12@--> Shift
    Shift e13@-->|"A"| And
    Clock e14@-->|"B"| And
    Lamp_8 e15@-->|"W"| Register
    Lamp_4 e16@-->|"D0"| Register
    Lamp_5 e17@-->|"D1"| Register
    Lamp_6 e18@-->|"D2"| Register
    Lamp_7 e19@-->|"D3"| Register
    Lamp_9 e20@-->|"W"| Register_2
    Lamp_14 e21@-->|"D0"| Register_2
    Lamp_13 e22@-->|"D1"| Register_2
    Lamp_12 e23@-->|"D2"| Register_2
    Lamp_11 e24@-->|"D3"| Register_2
    Delay e25@--> Lamp
    Delay_2 e26@--> Lamp_2
    Counter e27@-->|"Q2 →"| Lamp_3
    Rom e28@-->|"Q0 →"| Lamp_4
    Rom e29@-->|"Q1 →"| Lamp_5
    Rom e30@-->|"Q2 →"| Lamp_6
    Rom e31@-->|"Q3 →"| Lamp_7
    Rom e32@-->|"Q4 →"| Lamp_8
    Rom e33@-->|"Q5 →"| Lamp_9
    Rom e34@-->|"Q6 →"| Lamp_10
    Register e35@-->|"Q3 →"| Lamp_11
    Register e36@-->|"Q2 →"| Lamp_12
    Register e37@-->|"Q1 →"| Lamp_13
    Register e38@-->|"Q0 →"| Lamp_14
    Register_2 e39@-->|"Q3 →"| Lamp_15
    Register_2 e40@-->|"Q2 →"| Lamp_16
    Register_2 e41@-->|"Q1 →"| Lamp_17
    Register_2 e42@-->|"Q0 →"| Lamp_18
    e1@{ step: 10 }
    e2@{ step: 10 }
    e3@{ step: 10 }
    e4@{ step: 10 }
    e5@{ step: 1 }
    e6@{ step: 8 }
    e7@{ step: 2 }
    e8@{ step: 2 }
    e9@{ step: 4 }
    e10@{ step: 4 }
    e11@{ step: 3 }
    e12@{ step: 6 }
    e13@{ step: 7 }
    e14@{ step: 1 }
    e15@{ step: 6 }
    e16@{ step: 6 }
    e17@{ step: 6 }
    e18@{ step: 6 }
    e19@{ step: 6 }
    e20@{ step: 6 }
    e21@{ step: 8 }
    e22@{ step: 8 }
    e23@{ step: 8 }
    e24@{ step: 8 }
    e25@{ step: 3 }
    e26@{ step: 3 }
    e27@{ step: 2 }
    e28@{ step: 5 }
    e29@{ step: 5 }
    e30@{ step: 5 }
    e31@{ step: 5 }
    e32@{ step: 5 }
    e33@{ step: 5 }
    e34@{ step: 5 }
    e35@{ step: 7 }
    e36@{ step: 7 }
    e37@{ step: 7 }
    e38@{ step: 7 }
    e39@{ step: 9 }
    e40@{ step: 9 }
    e41@{ step: 9 }
    e42@{ step: 9 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5,Lamp_6,Lamp_7,Lamp_8,Lamp_9,Lamp_10,Lamp_11,Lamp_12,Lamp_13,Lamp_14,Lamp_15,Lamp_16,Lamp_17,Lamp_18 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Q3,Q2,Q1,Q0 pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of Program in their places, with the wires between them](Program.svg)

```bash
uv run circuit.py
uv run wirematrix open circuit.py
uv run circuit.py --program 'MOV A,9; MOV B,A; MOV A,0; JMP 0'
```

The script prints the orders as they are done, with their addresses and words, and what B gives after each of them:

```text
0  0010101  MOV A,5   B = 0
1  0100000  MOV B,A   B = 5
2  0011100  MOV A,12  B = 5
3  0010011  MOV A,3   B = 5
4  0100000  MOV B,A   B = 3
5  1000000  JMP 0     B = 3
0  0010101  MOV A,5   B = 3
1  0100000  MOV B,A   B = 5
```

`--program` is another program, with at most 8 orders and numbers from 0 to 15. The places that are left are `NOP`. The wires are the same for each program, and only the electrons in the loops of the memory differ.

## What had to come together

- **All the bits of an address.** The counter changes its highest bit last, as the carry goes through the other ones first. From 3 to 4 all three bits change, and for a moment the number would be 0. A memory that looks just then gives the order at the address 0, and A gets a 5 that
  nobody wanted. So the two lower bits wait in a `Delay` for the highest one.
- **The counter and the memory.** The memory looks for a word once in a round, every 96 generations, and the address must not change while it does. The clock starts so that the counter changes at a safe moment.
- **The jump and the clock.** What `JMP` says is about the next tick and not about the one that brought the order. The signal has a whole tick to get to the gate.

## What is missing to a processor

- It cannot calculate. With an adder between the registers, `ADD A,B` would be one more bit in the word.
- It jumps to one place only, and always. A counter that can take any number would jump anywhere, and a gate that asks whether A is 0 would make it a decision. These two turn a list of orders into a program that can count, wait and choose.
- Its memory can only be read. [The one in the other example](../ram) can be written, and then a program can keep what it has found out.

The comments in `circuit.py` explain how it is built, and the ones of `Counter`, `Rom` and `Register` in the library how these work.
