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

from wireworld.element import Input, Output, Shape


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
    ]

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
        # For signals that follow faster. It is made of two AND-NOT gates. In the middle A and B are joined as in Or,
        # and this "A or B" goes both up and down. A goes also around the top, and B around the bottom, to meet it at
        # a bar. What passes at the top is "A or B, but not A", so only B, and at the bottom only A. At the end both
        # are joined.
        Shape(
            """
            ....++++....
            ...++##++++.
            ..++#++#+#++
            ..+#++###+#+
            +++#+#+##+#+
            A#+#++##++#+
            ++#++++#++#+
            +######++##Y
            ++#++++#++#+
            B#+#++##++#+
            +++#+#+##+#+
            ..+#++###+#+
            ..++#++#+#++
            ...++##++++.
            ....++++....
            """,
            delay=16,
            period='3+',
        ),
    ]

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
        # The large shape of Xor, as its small one is too slow for this rhythm, and the inverter of Not with its loop of 4 cells
        # right behind it. What comes out of Xor stops the loop for one round.
        Shape(
            """
            ....++++.........
            ...++##++++......
            ..++#++#+#++.....
            ..+#++###+#+.....
            +++#+#+##+#+.+++.
            A#+#++##++#+++#++
            ++#++++#++#+##+*+
            +######++####+@++
            ++#++++#++#+###+.
            B#+#++##++#++#+++
            +++#+#+##+#+++*@Y
            ..+#++###+#+.++++
            ..++#++#+#++.....
            ...++##++++......
            ....++++.........
            """,
            delay=21,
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
    ]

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
        # For signals that follow faster: the upper half of the large Xor. In the middle A and B are joined as in Or, and
        # this "A or B" goes up. B goes around the top as well and meets it at a bar. There it stops what comes with it, so
        # only A alone gets to Y.
        Shape(
            """
            ....++++...
            ...++##++++
            ..++#++#+#Y
            ..+#++###++
            +++#+#+##+.
            B#+#++##++.
            ++#++++#+..
            +######++..
            ++#++++....
            A#++.......
            +++........
            """,
            delay=12,
            period='3+',
        ),
    ]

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

    def logic(self) -> None:
        self.Y = not (self.A or self.B)
