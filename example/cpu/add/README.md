# ADD

A number goes into one register, and is added to the one in another. With this order the processor calculates.

![Numbers come from tapes into the register A, and the register B takes them or adds them to what it has](add.gif)

[The example with `MOV`](../mov) has two registers as well, and the number of A can only be copied to B there. Here it goes through an adder on its way:

| Order     | What happens                                                    |
| --------- | --------------------------------------------------------------- |
| `MOV A,3` | The number 3, which is a part of the order, goes into A         |
| `MOV B,A` | The number of A goes into B, and the one that was there is gone |
| `ADD B,A` | The number of A is added to the one in B, and A has it still    |

The target comes first, as in `MOV`, so `ADD B,A` is `B = B + A`. A register that collects sums like this is called an accumulator.

## MOV is an addition too

The adder stands between both registers, and there is no way around it. It has no input that tells it what to do: it adds whatever comes, all the time. So each number that comes to B is a sum:

- `ADD B,A` is `B = B + A`.
- `MOV B,A` is `B = 0 + A`.

The number of B always goes back to the adder, but there is a gate in each of its four wires. With `ADD` the gates let it through, and with `MOV` they do not. No signal on a wire is a 0, so the adder gets a 0 then. Nothing has to choose between the sum and
the number of A, which would take a multiplexer for each bit.

An order is a few signals, and `ADD B,A` is `MOV B,A` with one signal more:

| Order | 1         | 2         | 3         | 4         | 5         | 6         | 7         | 8         |
| ----- | --------- | --------- | --------- | --------- | --------- | --------- | --------- | --------- |
|       | `MOV A,5` | `MOV B,A` | `MOV A,3` | `ADD B,A` | `ADD B,A` | `MOV A,6` | `ADD B,A` | `ADD B,A` |
| `WB`  | 0         | 1         | 0         | 1         | 1         | 0         | 1         | 1         |
| `WA`  | 1         | 0         | 1         | 0         | 0         | 1         | 0         | 0         |
| `ADD` | 0         | 0         | 0         | 1         | 1         | 0         | 1         | 1         |
| `D3`  | 0         | 0         | 0         | 0         | 0         | 0         | 0         | 0         |
| `D2`  | 1         | 0         | 0         | 0         | 0         | 1         | 0         | 0         |
| `D1`  | 0         | 0         | 1         | 0         | 0         | 1         | 0         | 0         |
| `D0`  | 1         | 0         | 1         | 0         | 0         | 0         | 0         | 0         |
| A     | 5         | 5         | 3         | 3         | 3         | 6         | 6         | 6         |
| B     | 0         | 5         | 5         | 8         | 11        | 11        | 1         | 7         |

11 + 6 is 17, and B shows 1. Four bits are enough for 15, and after that it starts again with 0, as the counter of an old car does. The adder has an output for the bit that is missing, `Carry`, to which nothing is connected here. A processor keeps it in a flag.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "Add"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    BitSequence@{ shape: lean-r, label: "WB" }
    BitSequence_2@{ shape: lean-r, label: "WA" }
    BitSequence_3@{ shape: lean-r, label: "ADD" }
    BitSequence_4@{ shape: lean-r, label: "D3" }
    BitSequence_5@{ shape: lean-r, label: "D2" }
    BitSequence_6@{ shape: lean-r, label: "D1" }
    BitSequence_7@{ shape: lean-r, label: "D0" }
    And("And [#amp;]")
    And_2("And [#amp;]")
    And_3("And [#amp;]")
    Register("Register (A)")
    Adder("Adder [Σ]")
    Register_2("Register (B)")
    And_4("And [#amp;]")
    CrossAnd("And [#amp;]")
    CrossAnd_2("And [#amp;]")
    And_5("And [#amp;]")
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
    BitSequence e5@-->|"A"| And
    Clock e6@-->|"B"| And
    BitSequence_2 e7@-->|"A"| And_2
    Clock e8@-->|"B"| And_2
    BitSequence_3 e9@-->|"A"| And_3
    Clock e10@-->|"B"| And_3
    And_2 e11@-->|"W"| Register
    BitSequence_7 e12@-->|"D0"| Register
    BitSequence_6 e13@-->|"D1"| Register
    BitSequence_5 e14@-->|"D2"| Register
    BitSequence_4 e15@-->|"D3"| Register
    And_5 e16@-->|"A0"| Adder
    CrossAnd_2 e17@-->|"A1"| Adder
    Lamp_2 e18@-->|"A2"| Adder
    Lamp e19@-->|"A3"| Adder
    Lamp_4 e20@-->|"B0"| Adder
    Lamp_3 e21@-->|"B1"| Adder
    CrossAnd e22@-->|"B2"| Adder
    And_4 e23@-->|"B3"| Adder
    And e24@-->|"W"| Register_2
    Adder e25@-->|"S0 → D0"| Register_2
    Adder e26@-->|"S1 → D1"| Register_2
    Adder e27@-->|"S2 → D2"| Register_2
    Adder e28@-->|"S3 → D3"| Register_2
    And_3 e29@-->|"A"| And_4
    Register_2 e30@-->|"Q3 → B"| And_4
    And_3 e31@-->|"A"| CrossAnd
    Register_2 e32@-->|"Q2 → B"| CrossAnd
    And_3 e33@-->|"A"| CrossAnd_2
    Register_2 e34@-->|"Q1 → B"| CrossAnd_2
    And_3 e35@-->|"A"| And_5
    Register_2 e36@-->|"Q0 → B"| And_5
    Register e37@-->|"Q3 →"| Lamp
    Register e38@-->|"Q2 →"| Lamp_2
    Register e39@-->|"Q1 →"| Lamp_3
    Register e40@-->|"Q0 →"| Lamp_4
    Register_2 e41@-->|"Q3 →"| Lamp_5
    Register_2 e42@-->|"Q2 →"| Lamp_6
    Register_2 e43@-->|"Q1 →"| Lamp_7
    Register_2 e44@-->|"Q0 →"| Lamp_8
    e1@{ step: 4 }
    e2@{ step: 4 }
    e3@{ step: 4 }
    e4@{ step: 4 }
    e5@{ step: 1 }
    e6@{ step: 1 }
    e7@{ step: 1 }
    e8@{ step: 1 }
    e9@{ step: 1 }
    e10@{ step: 1 }
    e11@{ step: 2 }
    e12@{ step: 1 }
    e13@{ step: 1 }
    e14@{ step: 1 }
    e15@{ step: 1 }
    e16@{ step: 4 }
    e17@{ step: 4 }
    e18@{ step: 4 }
    e19@{ step: 4 }
    e20@{ step: 4 }
    e21@{ step: 4 }
    e22@{ step: 4 }
    e23@{ step: 4 }
    e24@{ step: 2 }
    e25@{ step: 5 }
    e26@{ step: 5 }
    e27@{ step: 5 }
    e28@{ step: 5 }
    e29@{ step: 2 }
    e30@{ step: 3 }
    e31@{ step: 2 }
    e32@{ step: 3 }
    e33@{ step: 2 }
    e34@{ step: 3 }
    e35@{ step: 2 }
    e36@{ step: 3 }
    e37@{ step: 3 }
    e38@{ step: 3 }
    e39@{ step: 3 }
    e40@{ step: 3 }
    e41@{ step: 3 }
    e42@{ step: 3 }
    e43@{ step: 3 }
    e44@{ step: 3 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Lamp,Lamp_2,Lamp_3,Lamp_4,Lamp_5,Lamp_6,Lamp_7,Lamp_8 lamp
    classDef data fill:#f3e6d3,stroke:#7a4616,color:#000
    class BitSequence,BitSequence_2,BitSequence_3,BitSequence_4,BitSequence_5,BitSequence_6,BitSequence_7 data
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class Q3,Q2,Q1,Q0 pin
```

And this is where everything is, with the ways of the wires. The two that come back from B over the top are for the higher bits, and the two below for the lower ones:

![The tapes and the clock at the left, the register A, the adder and the register B from left to right, and wires from B back to the adder around all of it](Add.svg)

```bash
uv run circuit.py
uv run wirematrix open circuit.py
uv run circuit.py --program 'MOV A,1; MOV B,A; ADD B,A; MOV A,7; ADD B,A'
```

The script prints the orders, and what B gives after each of them:

```text
MOV A,5  B = 0
MOV B,A  B = 5
MOV A,3  B = 5
ADD B,A  B = 8
ADD B,A  B = 11
MOV A,6  B = 11
ADD B,A  B = 1
ADD B,A  B = 7
```

`--program` is another list, with at most 8 orders and numbers from 0 to 15. The last one is repeated until the tapes are full. With `ADD B,A` at the end B goes on counting by the number of A.

## Source and target at once

In `ADD B,A` the register B gives a number and gets the sum of it. This looks like a circle without a beginning: a new number in B makes a new sum, which would be a new number in B again. It is not one, as B takes a number only when a signal comes on `W`. For one period after
it B still shows the old number. So the adder gets the old one, B takes the sum once, and the next sum has to wait for the next order.

But the wait has to be long enough. The new number leaves B, goes back around the register A, through a gate and the adder, and the sum has to be at B before the next order comes. This takes 486 generations, and the clock ticks each 486, so there is not
a single signal to spare. Nothing else in the circuit limits the clock. In every processor there is such a way, called the critical path, and it is the reason why a processor cannot have any clock that one wishes. With a clock that is a little too fast the first `ADD` is still right, as B has had its number for long. Only
the second one in a row is wrong, as it adds to a number that has not come back yet. Such mistakes are hard to find, as most programs work.

An adder that is ready sooner would make this loop shorter. [How an adder can look ahead](../../basic/full-adder) is in the example of the full adder.

## Small tapes and a clock

In the example with `MOV` each tape is as long as the whole program takes. With a slow clock these would be long loops of wire. Here a tape has only 8 places, one for each order, and goes around once in 8 signals, so all the orders fly by many times until the clock
ticks. The clock picks one out: it ticks with each 81st signal. This is 8 times 10 and one more, so the tape has gone around 10 times and one place further, and the next order is there. In the same way a wheel in a film seems to turn slowly, when it turns nearly a whole time from one picture to the next.

The tapes `D` go to A without a gate. A sees all the numbers of the program fly by, and takes only the one that is there together with the signal on `WA`.

## What is missing to a processor

- The orders come from tapes, which always go around in the same way. [The next example](../program) has a memory for them, and a jump.
- It can add, but not subtract or compare. With more gates around the adder it becomes an arithmetic logic unit, in which an order chooses what to calculate.
- The carry is lost. In a flag it could decide whether the program jumps.

The comments in `circuit.py` explain how it is built, and the ones of `Adder` in the library how the adder works. [The accumulator](../accumulator) does the same bit after bit, with a single full adder.
