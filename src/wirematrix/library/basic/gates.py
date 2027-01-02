"""The basic gates.

A signal is an electron on a wire: 1 when it comes, 0 when it does not. All these gates are made with one rule of
WireWorld: a cell gets the electron when one or two of its neighbours are heads, and stays dark when there are three
or more. So the usual part of a gate is a bar of three cells next to a wire:

- When only one or two cells of the bar light up, the signal goes on.
- When all three do, the wire behind them stays dark. A second signal that lights the missing cell is
  therefore a way to stop the first one.
- A signal that comes into the middle of a bar from its side lights all of it, and so it cannot go back or
  into another wire on the same side. This makes the bar a diode as well.
"""

from wirematrix.element import Input, Output, Shape


class Not:
    """Y is 1 when A is 0, and 0 when A is 1.

    The inverter. It turns "there is" into "there is not", which no combination of And and Or can do, and so it is
    what makes a set of gates complete: with And and Not, or with Or and Not, any logic can be built.

    In WireWorld it is harder than it looks, as 0 is no electron at all, and a wire cannot make one from nothing. So
    there has to be a source inside: a loop with an electron that goes around and sends a signal to Y in each round. A
    signal on A has only to stop it. The price is a rhythm: A is read once in a round, as long as the loop, and Y
    gives a signal in every round without A, also when nobody asks.
    """

    A: Input
    Y: Output

    symbol = '1\\'

    shapes = [
        # A loop of 4 cells, the shortest one. It touches a bar of three cells and lights two of them in each round,
        # and they light the way to Y. A signal on A lights the third one at the same time, and Y stays dark.
        Shape(
            """
            ..+++.
            +++#++
            +##+*+
            A#+@++
            +###+.
            ++#+++
            .++*@Y
            ..++++
            """,
            delay=5,
            period=4,
        ),
        # A loop of 6 cells. Its signal goes up past the middle of a bar, to Y. A lights the whole bar at that moment
        # and stops it. It is an AND-NOT gate, "the loop and not A".
        Shape(
            """
            +++++++
            +#+##*@
            A##++++
            +#+#++.
            +++@#++
            .+*++#+
            .++##++
            ..++++.
            """,
            delay=6,
            period=6,
            at={'Y': (6, 1)},
        ),
        # A loop of 6 cells that stands above a small ring and sends a signal down at both of its sides. The one at the side of Y
        # comes first. It gets out, and lights the top and the bottom of the ring. So the other signal finds three heads
        # around the next cell, both of these and the loop's own, and ends there. A signal on A turns this round: it lights the top and
        # the bottom first, and now the cell before Y has three heads around it and stays dark. No cell has more than 4
        # neighbours, and no three cells touch each other. It is the fastest one for 6, but higher than the one above.
        Shape(
            """
            ...+++.
            .+++#++
            .++#+#+
            .++#+*+
            ++#+@++
            +#+++#+
            +#+#+#+
            ++#+#++
            .A+#+Y.
            .++++..
            """,
            delay=4,
            period=6,
            facing={'A': 'W', 'Y': 'E'},
        ),
    ]

    verilog = 'assign Y = ~A;'

    def logic(self) -> None:
        self.Y = not self.A


class Or:
    """Y is 1 when A or B is 1, or both.

    It joins two wires into one: whoever sends a signal, it gets to Y. In electronics the wires cannot be simply
    joined, as one output would work against the other. In WireWorld they can, but then a signal from A would also run
    back along the wire of B.
    """

    A: Input
    B: Input
    Y: Output

    symbol = '≥1'

    shapes = [
        # This is what the bar is for. A signal from A or B lights all of it, so the other input sees three heads and
        # stays dark, while Y, at the end of the bar, sees only one. Two signals at once light the same bar, and give
        # one signal.
        Shape(
            """
            ++A++
            +###Y
            ++B++
            """,
            delay=2,
            period='3+',
        ),
    ]

    verilog = 'assign Y = A | B;'

    def logic(self) -> None:
        self.Y = self.A or self.B


class Xor:
    """Y is 1 when A and B are different.

    The exclusive or: one or the other, but not both. It is the last digit of a sum of two bits, as 1 + 1 is 10, and
    so it is in the heart of every adder. It also compares two bits, tells whether the number of ones is odd (the
    parity, which finds errors in memory and in transmission), and inverts a signal on demand: A xor 1 is not A.

    In electronics it is a costly gate, four Nand when it is made of these. In WireWorld it is natural, as electrons
    that meet stop each other.
    """

    A: Input
    B: Input
    Y: Output

    symbol = '=1'

    shapes = [
        # A lights a bar at the top and B one at the bottom, and between them and Y there are three cells in a column.
        # One signal lights two of them, and Y gets it. Two signals light all three, and Y stays dark. The bars keep a
        # signal from going back to the other input. It works for signals at least 5 generations apart, as its cells
        # need time to get ready again.
        Shape(
            """
            ++A++++
            +####++
            +#++##Y
            +####++
            ++B++++
            """,
            delay=4,
            period='5+',
        ),
        # For signals 4 generations apart. The column before Y works as in the small one: one signal lights two of its cells, and two signals light all
        # three. The small one is not ready for the next signals so soon, as an electron goes back from there to the other input. Here each signal
        # sends a copy of itself through the middle to the other side, one generation later. The two electrons meet there and stop each other.
        Shape(
            """
            ++++++....
            A+###++...
            +#+++#++..
            ++#+###+++
            ++#++#+##+
            +####+++#Y
            ++#++#+##+
            ++#+###+++
            +#+++#++..
            B+###++...
            ++++++....
            """,
            delay=9,
            period='4+',
            facing={'A': 'W', 'B': 'W'},
        ),
        # For signals that follow as fast as they can. It is made of two AND-NOT gates. At the left A and B are joined as in Or,
        # and this "A or B" goes both up and down on the way to the right. A goes also around the top, and B around the bottom, to meet it at
        # a bar. What passes at the top is "A or B, but not A", so only B, and at the bottom only A. At the end both
        # are joined.
        Shape(
            """
            ..++++.....
            .++##++++..
            ++#++#+#++.
            +#++###+#+.
            +#+#+##+#+.
            A#++##++#+.
            ++#+#++#+++
            +###++####Y
            ++#+#++#+++
            B#++##++#+.
            +#+#+##+#+.
            +#++###+#+.
            ++#++#+#++.
            .++##++++..
            ..++++.....
            """,
            delay=15,
            period='3+',
        ),
        # For a rhythm of exactly 4, the fastest one. It is the small one with a loop at the top. A and B come down at both sides, and an electron
        # of the loop follows each of them one generation later. So it stops what comes back from the other side, as the copies do above.
        Shape(
            """
            ..+++..
            .++#++.
            .+#+@+.
            +++*+++
            +#+@+#+
            A##+##B
            +#+++#+
            ++#+#++
            .+###+.
            .++Y++.
            """,
            delay=4,
            period=4,
            facing={'B': 'E'},
        ),
    ]

    verilog = 'assign Y = A ^ B;'

    def logic(self) -> None:
        self.Y = self.A != self.B


class Xnor:
    """Y is 1 when A and B are the same.

    It is Xor with a Not after it, and it is the one that compares: two numbers are equal when Xnor says so for each pair
    of their bits. So it is the first gate of a comparator, and of anything that waits for a certain number, such as a code
    lock or a part of a memory that looks for its address. It is also the "if and only if" of logic, as it is Imply in both
    directions.

    Two electrons that meet stop each other, which gives Xor for free, but Xnor has to give 1 for no signals at all. So it
    has its own source of electrons and its own rhythm, as Not.
    """

    A: Input
    B: Input
    Y: Output

    symbol = '=1\\'

    shapes = [
        # The shape of Xor for signals 4 generations apart, and the inverter of Not with its loop of 4 cells right behind it. They have one cell
        # in common. What comes out of Xor stops the loop for one round.
        Shape(
            """
            ++++++.........
            A+###++........
            +#+++#++...+++.
            ++#+###+++++*++
            ++#++#+##+*#+@+
            +####+++##*+#++
            ++#++#+##+*##+.
            ++#+###++++*+++
            +#+++#++..++@#Y
            B+###++....++++
            ++++++.........
            """,
            delay=14,
            period=4,
        ),
        # The small shape of Xor, with its inputs turned to the left, and the inverter with a loop of 6 cells. They are so close
        # that a single cell is left between the column where A and B stop each other and the bar that stops the loop.
        Shape(
            """
            +++.........
            A#++........
            ++#+++++++++
            +####+#+###*
            +#++####++++
            +####+#+@++.
            ++#+++++*@++
            B#++..+#++#+
            +++...++##++
            .......++++.
            """,
            delay=11,
            period=6,
            at={'Y': (11, 3)},
        ),
        # The same of the fastest Xor, which has a loop of its own. It is the smallest one for a rhythm of 4, but A and B come from both
        # sides and Y leaves at the bottom.
        Shape(
            """
            ..+++...
            .++#++..
            .+#+@+..
            +++*+++.
            +#+@+#+.
            A##+##B.
            +#+++#+.
            ++#+#++.
            .+###+..
            .++#++..
            .+###++.
            ++#+##++
            +#+@#+*+
            ++*+++@+
            .+++.+Y+
            """,
            delay=9,
            period=4,
            facing={'A': 'W', 'B': 'E', 'Y': 'S'},
        ),
    ]

    verilog = 'assign Y = ~(A ^ B);'

    def logic(self) -> None:
        self.Y = self.A == self.B


class Nimply:
    """Y is 1 when A is 1 and B is 0: A does not imply B.

    B is a stop for A: a signal passes unless it is forbidden. It is also called AND-NOT or the inhibit gate, and it is what
    an alarm has that can be switched off, or a machine that does not start while its door is open. For two bits as
    numbers it tells that A is greater than B.

    Most signals in WireWorld are stopped in this way, so it is hidden in many other gates: Not is "a signal of the loop,
    and not A". Here the signal comes from the outside in place of a loop, so there is no rhythm to keep. Two of them
    make an And, as A and not (A and not B) is A and B.
    """

    A: Input
    B: Input
    Y: Output

    shapes = [
        # A goes down to a single cell above the middle of a bar, and up again to Y. B lights the whole bar at the moment
        # before, and next to three heads that cell stays dark. A alone lights the bar too, but from the middle, so
        # all of it at once, and nothing gets out to B. The bar needs time to get ready again, so it works for signals at
        # least 5 generations apart.
        Shape(
            """
            +++++
            A#+#Y
            ++#++
            +###+
            ++B++
            """,
            delay=4,
            period='5+',
        ),
        # For signals that follow faster: the upper half of the large Xor. At the left A and B are joined as in Or, and this "A or B"
        # goes along the bottom and lights a bar from below, before Y. B goes around the top as well and comes to the same bar from above, at the same
        # moment. Then each cell of it has three heads around and stays dark, so only A alone gets to Y. The stop never comes without the
        # signal that it has to stop, so it does not light the bar itself, and the next signal finds it ready.
        Shape(
            """
            ...+++++..
            ..++###+++
            .++#+++#+Y
            .B+#++###+
            ++#++#+##+
            +###++##++
            ++#+#+#++.
            .A+++#++..
            .+..+++...
            """,
            delay=9,
            period='3+',
            facing={'A': 'W', 'B': 'W'},
        ),
        # For a rhythm of exactly 4: the small one with a loop beside it. When A comes alone, it lights the bar and runs back towards B, where it would
        # meet the next signal. The loop sends an electron there in each period, just behind B, so that one finds only cells that are not
        # ready.
        Shape(
            """
            ..+++++++.
            +B#+@++*++
            +++#@*#+@+
            A#++@++#++
            +#+###+++.
            +#++#++...
            ++##+Y+...
            .++++.....
            """,
            delay=6,
            period=4,
            facing={'B': 'W', 'Y': 'S'},
        ),
    ]

    verilog = 'assign Y = A & ~B;'

    def logic(self) -> None:
        self.Y = self.A and not self.B


class Imply:
    """Y is 0 only when A is 1 and B is 0: if A, then B.

    It checks a rule. "When the machine runs, the door is closed" is broken in one case only, when the machine runs and the
    door is not closed. While the machine stands, the rule holds, whatever the door does. For two bits as numbers it tells that A is
    not greater than B. It is Nimply with a Not after it, and the only gate next to Nimply for which it matters which of
    the inputs is which.

    "If A, then B" is the same as "not A, or B", and it is made like that. As Not, it gives 1 for no signals at all, so it
    has its own source of electrons and its own rhythm.
    """

    A: Input
    B: Input
    Y: Output

    shapes = [
        # The upper half is the inverter of Not, with its loop of 4 cells. Its signal comes from above into the middle of
        # a bar, and B from below at the same moment. Any of them lights all of the bar, so it gets to Y and not into the way of
        # the other one. It is Nand with a plain wire in the place of the second inverter.
        Shape(
            """
            ..+++.
            +++#++
            +##+*+
            A#+@++
            +###+.
            ++#+++
            +***@Y
            ++#+++
            B#++..
            +++...
            """,
            delay=5,
            period=4,
        ),
        # The same, with an inverter whose loop has 6 cells.
        Shape(
            """
            ..++++.
            .++##++
            .+*++#+
            +++@#++
            +#+#++.
            A##++..
            +#+#++.
            ++++#++
            ..+***@
            ++++#++
            B###++.
            +++++..
            """,
            delay=6,
            period=6,
            at={'Y': (6, 8)},
        ),
    ]

    verilog = 'assign Y = ~A | B;'

    def logic(self) -> None:
        self.Y = not self.A or self.B


class Nand:
    """Y is 0 only when both A and B are 1.

    It is And with a Not after it, and it is enough for everything: any other gate can be made of Nand alone. Not is a
    Nand with one signal on both inputs, And is a Nand and such a Not, and so on up to a whole computer. In silicon it
    is also cheaper than And, and that is why many chips are full of them.

    As Not, it has to give 1 for no signals at all, so it has its own source of electrons and its own rhythm.
    """

    A: Input
    B: Input
    Y: Output

    symbol = '&\\'

    shapes = [
        # "Not both" is the same as "not A, or not B". So there are two inverters of Not, one for each input, and
        # their outputs meet in the bar of an Or in the middle. Y is silent only when both of them are stopped.
        Shape(
            """
            ..+++.
            +++#++
            +##+*+
            A#+@++
            +###+.
            ++#+++
            +***@Y
            ++#+++
            +###+.
            B#+@++
            +##+*+
            +++#++
            ..+++.
            """,
            delay=5,
            period=4,
        ),
        # The same, of two inverters with loops of 6 cells.
        Shape(
            """
            ..++++.
            .++##++
            .+*++#+
            +++@#++
            +#+#++.
            A##++..
            +#+#++.
            ++++#++
            ..+***@
            ++++#++
            +#+#++.
            B##++..
            +#+#++.
            +++@#++
            .+*++#+
            .++##++
            ..++++.
            """,
            delay=6,
            period=6,
            at={'Y': (6, 8)},
        ),
    ]

    verilog = 'assign Y = ~(A & B);'

    def logic(self) -> None:
        self.Y = not (self.A and self.B)


class Nor:
    """Y is 1 only when both A and B are 0.

    It is Or with a Not after it. As Nand, it is enough to make any other gate: the computer that took people to the
    Moon, the Apollo Guidance Computer, was built of Nor gates only. Two of them that hold each other are the classic
    flip-flop.

    As Not, it gives 1 for no signals at all, so it has its own source of electrons and its own rhythm.
    """

    A: Input
    B: Input
    Y: Output

    symbol = '≥1\\'

    shapes = [
        # "Neither" needs only one inverter: A and B are joined first, in the bar of an Or at the left, and any of
        # them stops the loop of 4 cells as in Not.
        Shape(
            """
            ++..+++.
            A++++@++
            +#+@*+#+
            ###@+#++
            +#+@**+.
            B+++@+++
            ++.++##Y
            ....++++
            """,
            delay=7,
            period=4,
        ),
        # The same, with a loop of 6 cells.
        Shape(
            """
            ++........
            A+++++++++
            +#++@+@##Y
            ####@*++++
            +#++@+#++.
            B+++++##++
            ++..+#++*+
            ....++#@++
            .....++++.
            """,
            delay=9,
            period=6,
        ),
    ]

    verilog = 'assign Y = ~(A | B);'

    def logic(self) -> None:
        self.Y = not (self.A or self.B)
