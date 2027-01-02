# Full adder

It adds two bits and the carry of a lower position, as we do on paper, digit by digit. It is made of two half adders, and an
`Or` for their carries, as there is never more than one.

Four of them in a row add numbers from 0 to 15. The carry goes through them one after another like a wave, so this is called
a ripple-carry adder.

`circuit.py` has:

- `HalfAdder`, an element of this project. It is made of elements of the library with `Composite`, and used like a
  gate. It has two shapes, for signals 5 or more generations apart, and a larger one for
  signals 4 generations apart.
- `FullAdder` takes signals 5 or more generations apart.
- `FullAdderFor4` has `period=4`, so the faster shape of `HalfAdder` is chosen. It is larger and takes longer
  to answer, but it works together with `Nand`, `Nor` and `Not`, whose clocks give a signal every 4 generations.

`four_bits.py` makes `FullAdder` an element in the same way, and joins four of them: the carry of each one goes to
the next. `Adder` and `AdderFor4` add two numbers from 0 to 15. The bits of the result do not leave together: a
higher one waits for the carry of the lower ones, so it comes later.

This is the full adder. The dots go along the wires as the signals do:

```mermaid
---
title: "FullAdder"
---
flowchart LR
    CarryIn(["CarryIn (CIN)"])
    A(["A"])
    B(["B"])
    HalfAdder("HALF ADDER 1")
    HalfAdder_2("HALF ADDER 2")
    Or("Or [≥1]")
    Alarm@{ shape: dbl-circ, label: " " }
    Alarm_2@{ shape: dbl-circ, label: " " }
    Alarm_3@{ shape: dbl-circ, label: " " }
    Alarm_4@{ shape: dbl-circ, label: " " }
    Alarm_5@{ shape: dbl-circ, label: " " }
    Sum(["Sum"])
    Carry(["Carry"])
    Alarm_4 e1@--> Sum
    Alarm_5 e2@--> Carry
    Alarm e3@-->|"A"| HalfAdder
    Alarm_2 e4@-->|"B"| HalfAdder
    Alarm_3 e5@-->|"A"| HalfAdder_2
    HalfAdder e6@-->|"Sum → B"| HalfAdder_2
    HalfAdder_2 e7@-->|"Carry → A"| Or
    HalfAdder e8@-->|"Carry → B"| Or
    A e9@--> Alarm
    B e10@--> Alarm_2
    CarryIn e11@--> Alarm_3
    HalfAdder_2 e12@-->|"Sum →"| Alarm_4
    Or e13@--> Alarm_5
    e1@{ step: 5 }
    e2@{ step: 6 }
    e3@{ step: 2 }
    e4@{ step: 2 }
    e5@{ step: 2 }
    e6@{ step: 3 }
    e7@{ step: 4 }
    e8@{ step: 3 }
    e9@{ step: 1 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 4 }
    e13@{ step: 5 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Alarm,Alarm_2,Alarm_3,Alarm_4,Alarm_5 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class CarryIn,A,B,Sum,Carry pin
```

These are the same parts where they really are, with the ways of the wires:

![The parts of FullAdder in their places, with the wires between them](FullAdder.svg)

And these are four of them in a row:

```mermaid
---
title: "Adder"
---
flowchart LR
    CarryIn(["CarryIn (CIN)"])
    A0(["A0"])
    B0(["B0"])
    A1(["A1"])
    B1(["B1"])
    A2(["A2"])
    B2(["B2"])
    A3(["A3"])
    B3(["B3"])
    Alarm@{ shape: dbl-circ, label: " " }
    FullAdder("FullAdder")
    Alarm_2@{ shape: dbl-circ, label: " " }
    Alarm_3@{ shape: dbl-circ, label: " " }
    Alarm_4@{ shape: dbl-circ, label: " " }
    FullAdder_2("FullAdder")
    Alarm_5@{ shape: dbl-circ, label: " " }
    Alarm_6@{ shape: dbl-circ, label: " " }
    Alarm_7@{ shape: dbl-circ, label: " " }
    FullAdder_3("FullAdder")
    Alarm_8@{ shape: dbl-circ, label: " " }
    Alarm_9@{ shape: dbl-circ, label: " " }
    Alarm_10@{ shape: dbl-circ, label: " " }
    FullAdder_4("FullAdder")
    Alarm_11@{ shape: dbl-circ, label: " " }
    Alarm_12@{ shape: dbl-circ, label: " " }
    Alarm_13@{ shape: dbl-circ, label: " " }
    Alarm_14@{ shape: dbl-circ, label: " " }
    S0(["S0"])
    S1(["S1"])
    S2(["S2"])
    S3(["S3"])
    Carry(["Carry"])
    Alarm_4 e1@--> S0
    Alarm_7 e2@--> S1
    Alarm_10 e3@--> S2
    Alarm_13 e4@--> S3
    Alarm_14 e5@--> Carry
    CarryIn e6@--> Alarm
    Alarm_2 e7@-->|"A"| FullAdder
    Alarm_3 e8@-->|"B"| FullAdder
    Alarm e9@-->|"CarryIn"| FullAdder
    A0 e10@--> Alarm_2
    B0 e11@--> Alarm_3
    FullAdder e12@-->|"Sum →"| Alarm_4
    Alarm_5 e13@-->|"A"| FullAdder_2
    Alarm_6 e14@-->|"B"| FullAdder_2
    FullAdder e15@-->|"Carry → CarryIn"| FullAdder_2
    A1 e16@--> Alarm_5
    B1 e17@--> Alarm_6
    FullAdder_2 e18@-->|"Sum →"| Alarm_7
    Alarm_8 e19@-->|"A"| FullAdder_3
    Alarm_9 e20@-->|"B"| FullAdder_3
    FullAdder_2 e21@-->|"Carry → CarryIn"| FullAdder_3
    A2 e22@--> Alarm_8
    B2 e23@--> Alarm_9
    FullAdder_3 e24@-->|"Sum →"| Alarm_10
    Alarm_11 e25@-->|"A"| FullAdder_4
    Alarm_12 e26@-->|"B"| FullAdder_4
    FullAdder_3 e27@-->|"Carry → CarryIn"| FullAdder_4
    A3 e28@--> Alarm_11
    B3 e29@--> Alarm_12
    FullAdder_4 e30@-->|"Sum →"| Alarm_13
    FullAdder_4 e31@-->|"Carry →"| Alarm_14
    e1@{ step: 4 }
    e2@{ step: 5 }
    e3@{ step: 6 }
    e4@{ step: 7 }
    e5@{ step: 7 }
    e6@{ step: 1 }
    e7@{ step: 2 }
    e8@{ step: 2 }
    e9@{ step: 2 }
    e10@{ step: 1 }
    e11@{ step: 1 }
    e12@{ step: 3 }
    e13@{ step: 2 }
    e14@{ step: 2 }
    e15@{ step: 3 }
    e16@{ step: 1 }
    e17@{ step: 1 }
    e18@{ step: 4 }
    e19@{ step: 2 }
    e20@{ step: 2 }
    e21@{ step: 4 }
    e22@{ step: 1 }
    e23@{ step: 1 }
    e24@{ step: 5 }
    e25@{ step: 2 }
    e26@{ step: 2 }
    e27@{ step: 5 }
    e28@{ step: 1 }
    e29@{ step: 1 }
    e30@{ step: 6 }
    e31@{ step: 6 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Alarm,Alarm_2,Alarm_3,Alarm_4,Alarm_5,Alarm_6,Alarm_7,Alarm_8,Alarm_9,Alarm_10,Alarm_11,Alarm_12,Alarm_13,Alarm_14 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class CarryIn,A0,B0,S0,A1,B1,S1,A2,B2,S2,A3,B3,S3,Carry pin
```

And this is where its parts are:

![The parts of Adder in their places, with the wires between them](Adder.svg)

```bash
uv run circuit.py
uv run circuit.py FullAdder
uv run wirematrix open circuit.py -a 1 -b 0 --carry-in 1 FullAdderFor4
uv run wirematrix open four_bits.py -a 6 -b 7 Adder
uv run wirematrix check circuit.py
uv run wirematrix export circuit.py --format png
```

The rings on the wires of inputs and outputs are alarms, lamps that stay lit: an electron stays in each one that a signal has passed, so
Golly shows both numbers and the result when all the other electrons are gone.

The script prints the results, taken from the simulation. With names of circuits after the script, only these are made.
`-a`, `-b` and, in `circuit.py`, `--carry-in` are the numbers to add. Without them the script prints a table, and in Golly the circuits of
`circuit.py` start with 1 + 1 + 1, and the ones of `four_bits.py` with 15 + 1, where the carry goes through all the bits.

`check` of `four_bits.py` takes a while, mostly in the built-in simulator. `--engine bgolly` is faster.

## A calculator with a keyboard and a screen

`calculator.py` adds digits that come while the circuit works. Type two of them, and the answer is there before the next line:

```console
$ uv run calculator.py --engine bgolly
7 5
7 + 5 = 12
9+9
9 + 9 = 18
```

The electrons get in and out as in any device that is connected to a computer. The keyboard knows digits, and the adder only signals, so there
is an interface between them:

| Digits    | `A3 A2 A1 A0` | `B3 B2 B1 B0` | `Carry S3 S2 S1 S0` | Result |
| --------- | ------------- | ------------- | ------------------- | ------ |
| `7` + `5` | `0 1 1 1`     | `0 1 0 1`     | `0 1 1 0 0`         | 12     |
| `9` + `9` | `1 0 0 1`     | `1 0 0 1`     | `1 0 0 1 0`         | 18     |

A 1 is an electron that is put on the end of a wire, and a 0 is no electron. The result is read from the ends of the other wires: `S0` 777 generations
later, and `Carry`, which had to go through all the digits, after 829. Nothing in the circuit tells that the result is ready. Who reads it
has to know the time, or takes an empty wire for a 0.

There are three ways to run it:

- `--engine model` is a simulation without WireWorld, and the default. It knows only what each gate does and how long the signals take.
- `--engine wireworld` and `--engine bgolly` are WireWorld: all the 8822 cells of the adder change in each generation, in Python or in Golly. The
  electrons on the wires are what adds the digits.
- `--engine golly` is the same in the window of Golly, to watch the electrons of your digits go through the adder. The keys `+` and `-` change the speed there,
  and space makes a pause.

While it waits for a line, no generation passes. So the world of the adder stands still, and for it the next digits come at once.

## The same of nine NOR gates

`NOR` alone is enough for any logic, so there is a full adder of nine such gates, the one that
[Wikipedia shows](https://en.wikipedia.org/wiki/File:Full_Adder_using_NOR_gates.svg). `nor.py` makes it: `NorFullAdder` takes signals every 6
generations, and `NorFullAdderFor4` every 4.

It has the same plan as the other one. In place of each half adder there is a block of four gates, which tells whether its two signals are the
same. Two of these one after the other give the sum. The first gate of a block tells that neither signal is there, and the ninth gate makes
the carry of that:

```mermaid
---
title: "NorFullAdder"
---
flowchart LR
    CarryIn(["CarryIn (CIN)"])
    A(["A"])
    B(["B"])
    subgraph First["First"]
        Nor("Nor [≥1#92;]")
        Nor_2("Nor [≥1#92;]")
        Nor_3("Nor [≥1#92;]")
        Nor_4("Nor [≥1#92;]")
    end
    subgraph Second["Second"]
        Nor_5("Nor [≥1#92;]")
        Nor_6("Nor [≥1#92;]")
        Nor_7("Nor [≥1#92;]")
        Nor_8("Nor [≥1#92;]")
    end
    Alarm@{ shape: dbl-circ, label: " " }
    Alarm_2@{ shape: dbl-circ, label: " " }
    Alarm_3@{ shape: dbl-circ, label: " " }
    Nor_9("Nor [≥1#92;]")
    Sum(["Sum"])
    Carry(["Carry"])
    Nor_8 e1@--> Sum
    Nor_9 e2@--> Carry
    Alarm e3@-->|"A"| Nor
    Alarm_2 e4@-->|"B"| Nor
    Alarm e5@-->|"A"| Nor_2
    Nor e6@-->|"B"| Nor_2
    Nor e7@-->|"A"| Nor_3
    Alarm_2 e8@-->|"B"| Nor_3
    Nor_2 e9@-->|"A"| Nor_4
    Nor_3 e10@-->|"B"| Nor_4
    Alarm_3 e11@-->|"A"| Nor_5
    Nor_4 e12@-->|"B"| Nor_5
    Alarm_3 e13@-->|"A"| Nor_6
    Nor_5 e14@-->|"B"| Nor_6
    Nor_5 e15@-->|"A"| Nor_7
    Nor_4 e16@-->|"B"| Nor_7
    Nor_6 e17@-->|"A"| Nor_8
    Nor_7 e18@-->|"B"| Nor_8
    A e19@--> Alarm
    B e20@--> Alarm_2
    CarryIn e21@--> Alarm_3
    Nor_5 e22@-->|"A"| Nor_9
    Nor e23@-->|"B"| Nor_9
    e1@{ step: 8 }
    e2@{ step: 7 }
    e3@{ step: 2 }
    e4@{ step: 2 }
    e5@{ step: 2 }
    e6@{ step: 3 }
    e7@{ step: 3 }
    e8@{ step: 2 }
    e9@{ step: 4 }
    e10@{ step: 4 }
    e11@{ step: 2 }
    e12@{ step: 5 }
    e13@{ step: 2 }
    e14@{ step: 6 }
    e15@{ step: 6 }
    e16@{ step: 5 }
    e17@{ step: 7 }
    e18@{ step: 7 }
    e19@{ step: 1 }
    e20@{ step: 1 }
    e21@{ step: 1 }
    e22@{ step: 6 }
    e23@{ step: 3 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Alarm,Alarm_2,Alarm_3 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class CarryIn,A,B,Sum,Carry pin
```

And this is where its parts are:

![The parts of NorFullAdder in their places, with the wires between them](NorFullAdder.svg)

`compare.py` puts both adders side by side, in the same rhythm:

```text
period  made of         cells       size   Sum  Carry
     6  half adders       825   175 x 79   186    190
     6  NOR              1451   278 x 62   321    321
     4  half adders      1389   219 x 68   250    252
     4  NOR              1818   288 x 62   357    359
```

With half adders it is better in everything but the height, for signals 6 generations apart by far. There are three reasons:

- `XOR` is cheap in WireWorld and `NOR` is not. Two electrons that meet stop each other by themselves, so a small `Xor` has only a few cells and
  answers after 4 generations. A `Nor` has to give 1 when nothing comes, so each one has a loop with an electron of its own, and it answers
  after 9.
- The way to the sum leads through six gates in place of two. A signal that skips some of them has to wait for the others, so its
  wire gets loops.
- For signals 4 generations apart the small `Xor` is too slow. The adder of half adders needs larger gates then, while the `Nor` for 4 is as
  small as the one for 6. So there the difference is smaller. In both, the largest parts are the two crossings, each made of three large
  `Xor`.

In a chip it is the other way round: `NOR` is one of the cheapest gates, and `XOR` is made of several. The point of such a circuit is that
one kind of part is enough. The Apollo Guidance Computer was built like that.

There are no lamps on the outputs, as they would always be lit: until the first signals have gone through all the wires, the last gate gets nothing
and gives 1.

```bash
uv run nor.py
uv run wirematrix open nor.py -a 1 -b 1 --carry-in 0 NorFullAdder
uv run compare.py
```

## Looking ahead for the carry

In a ripple-carry adder the last digit has to wait for the carries of all the others. `lookahead.py` has an adder that does not wait for each of
them, a [carry-lookahead adder](https://en.wikipedia.org/wiki/Carry-lookahead_adder).

Each digit knows from its own two bits what it will do with a carry, before any is there:

| A   | B   |                                                   |                   |
| --- | --- | ------------------------------------------------- | ----------------- |
| 0   | 0   | no carry goes out                                 |                   |
| 0   | 1   | it goes out when one comes in, so it _propagates_ | `P` = `A` xor `B` |
| 1   | 0   | the same                                          | `P` = `A` xor `B` |
| 1   | 1   | a carry goes out in any case, it is _generated_   | `G` = `A` and `B` |

The same can be told about two digits together. They generate a carry when the higher one does, or when the lower one does and the higher one lets it
through. They propagate one when both do:

```text
G = G1 or (P1 and G0)
P = P1 and P0
carry out = G or (P and carry in)
```

So the carry goes over two digits at once. `LookAhead` finds `P` and `G` of a pair, without waiting for anything, and `PairSums` makes the sums when the carry is there:

```mermaid
---
title: "Lookahead"
---
flowchart LR
    CarryIn(["CarryIn (CIN)"])
    A0(["A0"])
    B0(["B0"])
    A1(["A1"])
    B1(["B1"])
    A2(["A2"])
    B2(["B2"])
    A3(["A3"])
    B3(["B3"])
    Alarm@{ shape: dbl-circ, label: " " }
    LookAhead("LookAhead")
    PairSums("PairSums")
    Alarm_2@{ shape: dbl-circ, label: " " }
    Alarm_3@{ shape: dbl-circ, label: " " }
    Alarm_4@{ shape: dbl-circ, label: " " }
    Alarm_5@{ shape: dbl-circ, label: " " }
    Alarm_6@{ shape: dbl-circ, label: " " }
    Alarm_7@{ shape: dbl-circ, label: " " }
    LookAhead_2("LookAhead")
    PairSums_2("PairSums")
    Alarm_8@{ shape: dbl-circ, label: " " }
    Alarm_9@{ shape: dbl-circ, label: " " }
    Alarm_10@{ shape: dbl-circ, label: " " }
    Alarm_11@{ shape: dbl-circ, label: " " }
    Alarm_12@{ shape: dbl-circ, label: " " }
    Alarm_13@{ shape: dbl-circ, label: " " }
    Alarm_14@{ shape: dbl-circ, label: " " }
    S0(["S0"])
    S1(["S1"])
    S2(["S2"])
    S3(["S3"])
    Carry(["Carry"])
    Alarm_6 e1@--> S0
    Alarm_7 e2@--> S1
    Alarm_12 e3@--> S2
    Alarm_13 e4@--> S3
    Alarm_14 e5@--> Carry
    CarryIn e6@--> Alarm
    Alarm_2 e7@-->|"A0"| LookAhead
    Alarm_3 e8@-->|"B0"| LookAhead
    Alarm_4 e9@-->|"A1"| LookAhead
    Alarm_5 e10@-->|"B1"| LookAhead
    Alarm e11@-->|"CarryIn"| PairSums
    LookAhead e12@-->|"P0 → P0"| PairSums
    LookAhead e13@-->|"G0 → G0"| PairSums
    LookAhead e14@-->|"P1 → P1"| PairSums
    LookAhead e15@-->|"P → P"| PairSums
    LookAhead e16@-->|"G → G"| PairSums
    A0 e17@--> Alarm_2
    B0 e18@--> Alarm_3
    A1 e19@--> Alarm_4
    B1 e20@--> Alarm_5
    PairSums e21@-->|"S0 →"| Alarm_6
    PairSums e22@-->|"S1 →"| Alarm_7
    Alarm_8 e23@-->|"A0"| LookAhead_2
    Alarm_9 e24@-->|"B0"| LookAhead_2
    Alarm_10 e25@-->|"A1"| LookAhead_2
    Alarm_11 e26@-->|"B1"| LookAhead_2
    PairSums e27@-->|"Carry → CarryIn"| PairSums_2
    LookAhead_2 e28@-->|"P0 → P0"| PairSums_2
    LookAhead_2 e29@-->|"G0 → G0"| PairSums_2
    LookAhead_2 e30@-->|"P1 → P1"| PairSums_2
    LookAhead_2 e31@-->|"P → P"| PairSums_2
    LookAhead_2 e32@-->|"G → G"| PairSums_2
    A2 e33@--> Alarm_8
    B2 e34@--> Alarm_9
    A3 e35@--> Alarm_10
    B3 e36@--> Alarm_11
    PairSums_2 e37@-->|"S0 →"| Alarm_12
    PairSums_2 e38@-->|"S1 →"| Alarm_13
    PairSums_2 e39@-->|"Carry →"| Alarm_14
    e1@{ step: 5 }
    e2@{ step: 5 }
    e3@{ step: 6 }
    e4@{ step: 6 }
    e5@{ step: 6 }
    e6@{ step: 1 }
    e7@{ step: 2 }
    e8@{ step: 2 }
    e9@{ step: 2 }
    e10@{ step: 2 }
    e11@{ step: 2 }
    e12@{ step: 3 }
    e13@{ step: 3 }
    e14@{ step: 3 }
    e15@{ step: 3 }
    e16@{ step: 3 }
    e17@{ step: 1 }
    e18@{ step: 1 }
    e19@{ step: 1 }
    e20@{ step: 1 }
    e21@{ step: 4 }
    e22@{ step: 4 }
    e23@{ step: 2 }
    e24@{ step: 2 }
    e25@{ step: 2 }
    e26@{ step: 2 }
    e27@{ step: 4 }
    e28@{ step: 3 }
    e29@{ step: 3 }
    e30@{ step: 3 }
    e31@{ step: 3 }
    e32@{ step: 3 }
    e33@{ step: 1 }
    e34@{ step: 1 }
    e35@{ step: 1 }
    e36@{ step: 1 }
    e37@{ step: 5 }
    e38@{ step: 5 }
    e39@{ step: 5 }
    classDef lamp fill:#ffe066,stroke:#b08800,color:#000
    class Alarm,Alarm_2,Alarm_3,Alarm_4,Alarm_5,Alarm_6,Alarm_7,Alarm_8,Alarm_9,Alarm_10,Alarm_11,Alarm_12,Alarm_13,Alarm_14 lamp
    classDef pin fill:#ddf4ff,stroke:#54aeff,color:#000
    class CarryIn,A0,B0,A1,B1,S0,S1,A2,B2,A3,B3,S2,S3,Carry pin
```

And this is where its parts are:

![The parts of Lookahead in their places, with the wires between them](Lookahead.svg)

`Ripple` is the same without lookahead: a half adder for each digit finds its `P` and `G`, and `DigitSum` does the rest. `compare_carry.py` puts them
side by side, together with the four full adders of `four_bits.py` and with the `Adder` of the library, which is the flat one. The last columns tell after how many generations each output comes:

```text
period  carry                    cells        size    S0    S1    S2    S3  Carry
     6  lookahead                 7596   539 x 273   561   565   614   618    613
     6  ripple                    5773   547 x 250   562   584   614   648    652
     6  ripple, full adders       7104   766 x 167   777   793   809   825    829
     6  ripple, flat               747     63 x 55    62    66    70    74     76
     4  lookahead                13879   681 x 282   796   812   893   909    911
     4  ripple                    8265   657 x 212   690   712   740   770    772
     4  ripple, full adders      10368   942 x 166   973  1007  1041  1075   1077
     4  ripple, flat              1206    110 x 50   109   111   113   115    117
```

In electronics lookahead is the way to make a fast adder. Pairs can be joined to groups of four, these to groups of eight and so on, and for 64 bits the
carry goes through 6 levels in place of 64 digits. Here the gain is small, and for signals 4 generations apart it is a loss:

- **Wires that cross are expensive.** A chip has many layers of wires. In WireWorld each crossing is made of gates, and a pair needs seven of them more than two
  digits without lookahead. Three are in the way of the carry. With all the elements on this way it takes 45 generations to get through a pair, and 46
  through two digits that ripple. So the gates gain nothing, only the wires between them get shorter.
- **For signals 4 generations apart** a crossing takes 39 generations in place of 11. Then lookahead is slower and much larger.
- **A wire takes time as well.** The carry has to get from the first digit to the last one in any case, one cell in a generation. So the time grows with
  the number of digits, however clever the gates are.
- **It makes the adder answer sooner, not more often.** All of them take new numbers every 6 or 4 generations, as many additions are on their way at the same
  time. Lookahead helps only where the next addition has to wait for the result of the one before.

What helps more is to do first what needs no carry. In `four_bits.py` a full adder is one element, and all its inputs have to come together, so `A` and `B` wait
for the carry before anything is done with them. `Ripple` only splits it into two parts, and so it is faster and smaller.

The first three of each rhythm are the drawings that the framework finds by itself. With better places for the elements all of them would be faster, and the differences would be others.

### An adder without crossings

The flat one shows how much there was to gain. Its carry ripples as well, from digit to digit, but no wires cross in it. The half adder asks two gates about the same two bits, `A xor B` and
`A and B`, and for that the wires have to cross. This one asks one gate after another, and each of them uses what the one before has found:

```text
differ = A xor B
sum    = differ xor carry
both   = B, but not when they differ        the same as A and B
passed = differ, but not when the sum is 1  the same as differ and carry
carry  = both or passed
```

These are five gates for a digit, as in two half adders with an `Or`, but without the two crossings. The digits stand close to each other, on stairs, and the carry needs 16 generations for a digit,
or 26 with signals 4 generations apart. A part of the gain comes from the places of the gates, which were found by trying many of them, but without the crossings there is also much less to place.

In a chip it would be a bad trade. A crossing costs nearly nothing there, and here the carry has to wait for the sum, so it goes through one more gate in each digit. In WireWorld it is
worth far more to get rid of the crossings than to be clever with the carry.

```bash
uv run lookahead.py
uv run wirematrix open lookahead.py -a 15 -b 1 Lookahead
uv run compare_carry.py
```
