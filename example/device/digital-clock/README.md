# Digital clock

Hours and minutes on four displays, with a colon that blinks. It starts at the time of the computer and never stops. There is one [with seconds](#with-seconds) as well.

![It is 21:37, then 21:38, and so on](digital-clock.gif)

A clock is a thing that counts something regular. In a quartz watch it is a crystal that swings 32768 times in a second. Here it is an electron in a loop of 2016 cells, which comes to the exit once in half a minute. The
rest are counters in a row, and each one counts how many times the one before it went back to 0:

| counter       | goes up to | bits | gives a signal            |
| ------------- | ---------- | ---- | ------------------------- |
| half a minute | 1          | 1    | each minute               |
| minutes       | 9          | 4    | each 10 minutes           |
| tens          | 5          | 3    | each hour                 |
| hours         | 23         | 6    | none, a day is all it has |

Counters of bits go up to 1, 3, 7 or 15 by themselves, as each bit more makes the round twice as long. To turn back at 9, 5 or 23 they need a few gates that know the last number. These gates do not wait until a wrong number, such as 10, is there. They
see the last right one, and send the next signal another way: to the bits that have to go off, and past the one that would go on.

The first counter is a single flip-flop, and it has another work as well. It is on for the first half of each minute, and lights the colon.

This is what it is made of. The dots go along the wires as the signals do:

```mermaid
---
title: "DigitalClock"
---
flowchart LR
    Clock@{ shape: hourglass, label: "Clock" }
    FlipFlopT("FlipFlopT")
    Nimply("Nimply")
    subgraph Units["Units"]
        FlipFlopT_2("FlipFlopT (1)")
        And("And [#amp;]")
        CrossAnd("And [#amp;]")
        Nimply_2("Nimply")
        FlipFlopT_3("FlipFlopT (2)")
        And_2("And [#amp;]")
        FlipFlopT_4("FlipFlopT (4)")
        And_3("And [#amp;]")
        FlipFlopJK("FlipFlopJK (8)")
        Shift("Shift")
    end
    subgraph Tens["Tens"]
        FlipFlopT_5("FlipFlopT (1)")
        And_4("And [#amp;]")
        CrossAnd_2("And [#amp;]")
        Nimply_3("Nimply")
        FlipFlopT_6("FlipFlopT (2)")
        And_5("And [#amp;]")
        FlipFlopJK_2("FlipFlopJK (4)")
        Shift_2("Shift")
    end
    Delay@{ shape: delay, label: "Delay" }
    subgraph Hours["Hours"]
        FlipFlopT_7("FlipFlopT (1)")
        And_6("And [#amp;]")
        CrossAnd_3("And [#amp;]")
        Nimply_4("Nimply")
        FlipFlopT_8("FlipFlopT (2)")
        And_7("And [#amp;]")
        Nimply_5("Nimply")
        FlipFlopT_9("FlipFlopT (4)")
        And_8("And [#amp;]")
        FlipFlopJK_3("FlipFlopJK (8)")
        Shift_3("Shift")
        FlipFlopT_10("FlipFlopT (10)")
        And_9("And [#amp;]")
        FlipFlopJK_4("FlipFlopJK (20)")
    end
    Delay_2@{ shape: delay, label: "Delay" }
    SevenSegment("SevenSegment")
    SevenSegment_2("SevenSegment")
    SevenSegment_3("SevenSegment")
    SevenSegment_4("SevenSegment")
    Doubler("Doubler")
    Pixel("Pixel")
    Pixel_2("Pixel")
    Clock e1@--> FlipFlopT
    Clock e2@-->|"A"| Nimply
    FlipFlopT e3@-->|"B"| Nimply
    Nimply e4@--> FlipFlopT_2
    Nimply e5@-->|"A"| And
    FlipFlopT_2 e6@-->|"B"| And
    FlipFlopJK e7@-->|"A"| CrossAnd
    And e8@-->|"B"| CrossAnd
    And e9@-->|"A"| Nimply_2
    FlipFlopJK e10@-->|"B"| Nimply_2
    Nimply_2 e11@--> FlipFlopT_3
    Nimply_2 e12@-->|"A"| And_2
    FlipFlopT_3 e13@-->|"B"| And_2
    And_2 e14@--> FlipFlopT_4
    And_2 e15@-->|"A"| And_3
    FlipFlopT_4 e16@-->|"B"| And_3
    And_3 e17@-->|"J"| FlipFlopJK
    CrossAnd e18@-->|"K"| FlipFlopJK
    CrossAnd e19@--> Shift
    Delay e20@--> FlipFlopT_5
    Delay e21@-->|"A"| And_4
    FlipFlopT_5 e22@-->|"B"| And_4
    FlipFlopJK_2 e23@-->|"A"| CrossAnd_2
    And_4 e24@-->|"B"| CrossAnd_2
    And_4 e25@-->|"A"| Nimply_3
    FlipFlopJK_2 e26@-->|"B"| Nimply_3
    Nimply_3 e27@--> FlipFlopT_6
    Nimply_3 e28@-->|"A"| And_5
    FlipFlopT_6 e29@-->|"B"| And_5
    And_5 e30@-->|"J"| FlipFlopJK_2
    CrossAnd_2 e31@-->|"K"| FlipFlopJK_2
    CrossAnd_2 e32@--> Shift_2
    Shift e33@--> Delay
    Delay_2 e34@--> FlipFlopT_7
    Delay_2 e35@-->|"A"| And_6
    FlipFlopT_7 e36@-->|"B"| And_6
    FlipFlopJK_3 e37@-->|"A"| CrossAnd_3
    And_6 e38@-->|"B"| CrossAnd_3
    And_6 e39@-->|"A"| Nimply_4
    FlipFlopJK_3 e40@-->|"B"| Nimply_4
    Nimply_4 e41@--> FlipFlopT_8
    Nimply_4 e42@-->|"A"| And_7
    FlipFlopT_8 e43@-->|"B"| And_7
    And_7 e44@-->|"A"| Nimply_5
    FlipFlopJK_4 e45@-->|"B"| Nimply_5
    Nimply_5 e46@--> FlipFlopT_9
    Nimply_5 e47@-->|"A"| And_8
    FlipFlopT_9 e48@-->|"B"| And_8
    And_8 e49@-->|"J"| FlipFlopJK_3
    CrossAnd_3 e50@-->|"K"| FlipFlopJK_3
    CrossAnd_3 e51@--> Shift_3
    Shift_3 e52@--> FlipFlopT_10
    Shift_3 e53@-->|"A"| And_9
    FlipFlopT_10 e54@-->|"B"| And_9
    And_9 e55@-->|"J"| FlipFlopJK_4
    And_7 e56@-->|"K"| FlipFlopJK_4
    Shift_2 e57@--> Delay_2
    FlipFlopT_10 e58@-->|"B1"| SevenSegment
    FlipFlopJK_4 e59@-->|"B2"| SevenSegment
    FlipFlopT_7 e60@-->|"B1"| SevenSegment_2
    FlipFlopT_8 e61@-->|"B2"| SevenSegment_2
    FlipFlopT_9 e62@-->|"B4"| SevenSegment_2
    FlipFlopJK_3 e63@-->|"B8"| SevenSegment_2
    FlipFlopT_5 e64@-->|"B1"| SevenSegment_3
    FlipFlopT_6 e65@-->|"B2"| SevenSegment_3
    FlipFlopJK_2 e66@-->|"B4"| SevenSegment_3
    FlipFlopT_2 e67@-->|"B1"| SevenSegment_4
    FlipFlopT_3 e68@-->|"B2"| SevenSegment_4
    FlipFlopT_4 e69@-->|"B4"| SevenSegment_4
    FlipFlopJK e70@-->|"B8"| SevenSegment_4
    FlipFlopT e71@--> Doubler
    Doubler e72@--> Pixel
    Doubler e73@--> Pixel_2
    e1@{ step: 1 }
    e2@{ step: 1 }
    e3@{ step: 2 }
    e4@{ step: 3 }
    e5@{ step: 3 }
    e6@{ step: 4 }
    e7@{ step: 7 }
    e8@{ step: 5 }
    e9@{ step: 5 }
    e10@{ step: 7 }
    e11@{ step: 8 }
    e12@{ step: 8 }
    e13@{ step: 9 }
    e14@{ step: 10 }
    e15@{ step: 10 }
    e16@{ step: 11 }
    e17@{ step: 12 }
    e18@{ step: 6 }
    e19@{ step: 6 }
    e20@{ step: 8 }
    e21@{ step: 8 }
    e22@{ step: 9 }
    e23@{ step: 12 }
    e24@{ step: 10 }
    e25@{ step: 10 }
    e26@{ step: 12 }
    e27@{ step: 13 }
    e28@{ step: 13 }
    e29@{ step: 14 }
    e30@{ step: 15 }
    e31@{ step: 11 }
    e32@{ step: 11 }
    e33@{ step: 7 }
    e34@{ step: 13 }
    e35@{ step: 13 }
    e36@{ step: 14 }
    e37@{ step: 17 }
    e38@{ step: 15 }
    e39@{ step: 15 }
    e40@{ step: 17 }
    e41@{ step: 18 }
    e42@{ step: 18 }
    e43@{ step: 19 }
    e44@{ step: 20 }
    e45@{ step: 21 }
    e46@{ step: 22 }
    e47@{ step: 22 }
    e48@{ step: 23 }
    e49@{ step: 24 }
    e50@{ step: 16 }
    e51@{ step: 16 }
    e52@{ step: 17 }
    e53@{ step: 17 }
    e54@{ step: 18 }
    e55@{ step: 19 }
    e56@{ step: 20 }
    e57@{ step: 12 }
    e58@{ step: 18 }
    e59@{ step: 21 }
    e60@{ step: 14 }
    e61@{ step: 19 }
    e62@{ step: 23 }
    e63@{ step: 17 }
    e64@{ step: 9 }
    e65@{ step: 14 }
    e66@{ step: 12 }
    e67@{ step: 4 }
    e68@{ step: 9 }
    e69@{ step: 11 }
    e70@{ step: 7 }
    e71@{ step: 2 }
    e72@{ step: 3 }
    e73@{ step: 3 }
```

These are the same parts where they really are, with the ways of the wires:

![The parts of DigitalClock in their places, with the wires between them](DigitalClock.svg)

In the picture the folded loop at the top is the clock. Its signal goes all the way to the right, to the counter of the minutes. From there a carry goes to the left, from counter to counter, each of which stands right above its digits. Under the counters there are the
displays, with the memory that knows which bars make a digit.

```bash
uv run wirematrix open circuit.py
```

Most of the time only the last digit changes. The most interesting minute is the one before midnight, when the signal goes through all the counters:

```bash
uv run wirematrix open circuit.py --time 23:59
```

Without `--time` the clock begins with the time of the computer. In the picture it is 21:37.

The digits change one after another then, from the right to the left, so for a moment it is 23:00. The signal needs about 800 generations more to the hours than to the minutes, and the light fills the bars in some hundreds more. A minute takes 4032
generations, so there is enough time for that. With 67 generations per second in Golly the clock would even be right.

The time at the start is in the flip-flops: the ones that are on have electrons in their loops already. All the rest, each cell of each wire, is the same for every time of the day.

## With seconds

`seconds.py` has one more pair of digits, and both colons blink once in a second.

![It is 21:37:55, and soon 21:38:00](seconds.gif)

```bash
uv run wirematrix open seconds.py
uv run wirematrix open seconds.py --time 23:59:50
```

A second takes 1920 generations. At this speed, which is for example 60 pictures per second with 32 generations for each, it shows the right time. It is late only by the time that you need to
start it.

A carry needs longer than a second from the seconds to the hours. In the first clock one can see the digits change one after another, and here they all change at once. For this the
fast digits wait for the slow ones. The blocks of wire under the counters are delays, the longest ones under the seconds, and under the hours there are none:

| digits          | each bit waits | wires |
| --------------- | -------------- | ----- |
| hours           | 0              | 6     |
| tens of minutes | 828            | 3     |
| minutes         | 1236           | 4     |
| tens of seconds | 1746           | 3     |
| seconds         | 2154           | 4     |

The displays are dark at the start until the first numbers have come through.

## Parts for other clocks

Both clocks are made of the same parts, and another one can be, too:

| file          | what is there                                                     |
| ------------- | ----------------------------------------------------------------- |
| `counters.py` | the counters to 9, to 5 and to 23, and how they turn back         |
| `chain.py`    | a pair of counters to 59, and the way of a carry over a colon     |
| `face.py`     | the digits, the colons, and the delays for the ones that are fast |
| `setting.py`  | the time at the start                                             |

The comments in `circuit.py` and `seconds.py` explain how the clocks are built, and the ones in the parts how each of them works. For a counter that stands alone, see [decade-counter](../../sequential/decade-counter).
