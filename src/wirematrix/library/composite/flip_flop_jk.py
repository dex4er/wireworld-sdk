from wirematrix.circuit import Circuit, Composite
from wirematrix.element import Input, Output
from wirematrix.hardware import Hardware, binary, flip_flops
from wirematrix.library.basic import FlipFlopD, FlipFlopT, Xor
from wirematrix.library.basic.flip_flops import turned_on


def for_4() -> Circuit:
    circuit = Circuit('FlipFlopJKFor4', period=4)
    j = circuit.add_input('J', at=(0, 21))
    k = circuit.add_input('K', at=(0, 25))
    turned = circuit.add(FlipFlopT, at=(6, 8), orientation='r270')
    differ = circuit.add(Xor, at=(4, 18), variant=1)
    mark = circuit.add(FlipFlopD, at=(18, 10))
    changed = circuit.add(Xor, at=(31, 11), variant=1)

    j >> turned.T
    j >> differ.A
    k >> differ.B
    turned.Q >> mark.D
    differ.Y >> mark.C
    turned.Q >> changed.A
    mark.Q >> changed.B
    changed.Y >> circuit.add_output('Q', at=(40, 16))
    return circuit


def for_6() -> Circuit:
    circuit = Circuit('FlipFlopJKFor6', period=6)
    j = circuit.add_input('J', at=(0, 1))
    k = circuit.add_input('K', at=(0, 5))
    turned = circuit.add(FlipFlopT, at=(1, -14), orientation='m180')
    differ = circuit.add(Xor, at=(1, 1))
    mark = circuit.add(FlipFlopD, at=(6, -8), orientation='r90')
    changed = circuit.add(Xor, at=(14, 0))

    j >> turned.T
    j >> differ.A
    k >> differ.B
    turned.Q >> mark.D
    differ.Y >> mark.C
    turned.Q >> changed.A
    mark.Q >> changed.B
    changed.Y >> circuit.add_output('Q', at=(21, 1))
    return circuit


class FlipFlopJK:
    """A memory of one bit that takes two orders. J turns it on, K turns it off, and both together turn it over.

    It can do what all the other flip-flops do, each with its own way to connect it:

        J  K    the new state
        0  0    as it was
        1  0    1                 set, as S of a FlipFlopRS
        0  1    0                 reset, as R of it
        1  1    the other one     toggle, as T of a FlipFlopT

    In a FlipFlopRS one of two orders that come together has to win. Here they are an order of their own, so nothing is left without a meaning. In counters that
    do not simply go through all the numbers it saves gates, as each bit needs to be told only when to go on and when to go off.

    Q shows the state from before the signals, and the new one from the next period on, as in FlipFlopD. There is no input for a clock: the
    signals on J and K are the moments when something happens, as on T of a FlipFlopT. When a circuit has a clock, it comes through the gates before them.

    In textbooks Q comes back to two gates at the inputs, which let through only the order that changes something. In WireWorld that takes too long. A signal needs some
    generations for each gate, and the next one would come before the answer to the last one is there. So there is no way back here. The flip-flop is two simpler ones
    side by side, and its state is the difference between them:

        T    turns over with each signal on J
        D    takes the state of T from before this signal, when only one of J and K is there

        J    T turns over, and D has what was there before, so they differ      1
        K    T stays, and D has the same                                        0
        both T turns over, and D stays, so the difference turns over            the other one

    The loops of both keep their electrons by themselves, so new signals can come in each period.
    """

    J: Input
    K: Input
    Q: Output

    capacity = 1

    # Q does not depend on the signals of the same period, so it can come back to the inputs through gates.
    registered = True

    shapes = [
        # J goes up to the FlipFlopT, and down to the Xor that finds out whether J and K differ. This is the clock of the FlipFlopD in the middle, which
        # takes the state of the first one. The Xor at the right compares both of them. With signals 4 generations apart both Xor are of the fast kind.
        Composite(for_4),
        # The same with small Xor. The FlipFlopD is in the middle and turned down, and the signal from the FlipFlopT at the top goes around it to the last Xor.
        Composite(for_6),
    ]

    def __init__(self, on: bool = False) -> None:
        self.on = on
        if on:
            self.element = turned_on(FlipFlopJK, 'J')

    @property
    def verilog(self) -> Hardware:
        lines = """
            reg kept;
            assign Q = kept;
        """
        return Hardware([lines, flip_flops('kept', 'kept ? ~K : J')], {'START': binary([self.on])})

    def logic(self) -> None:
        self.Q = self.on
        self.on = not self.K if self.on else self.J
