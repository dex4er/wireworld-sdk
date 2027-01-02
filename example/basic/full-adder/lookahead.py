"""An adder of two numbers of 4 bits that looks ahead for its carries.

In the adder of four_bits.py each digit waits for the carry of the one before it. But most of the work can be done before any
carry is there. Each digit knows from its own two bits what it will do with a carry:

- It generates one when both bits are 1, whatever comes in: G = A and B.
- It propagates one when only a single bit is 1: the carry goes out when one comes in: P = A xor B.

These are just the two outputs of a half adder. And what holds for a digit holds for a pair of digits as well. A pair generates a
carry when the higher digit does, or when the lower one does and the higher one lets it through. It propagates when both do:

    G = G1 or (P1 and G0)
    P = P1 and P0

So a carry goes over two digits at once, through an AND and an OR in place of two of each:

    carry = G or (P and carry in)

The same step can be done again, with two pairs that make a group of four, and so on. With numbers of 64 bits it is worth it: the
carry goes through 6 levels of groups and not through 64 digits. This is the carry-lookahead adder, and the arithmetic of fast
processors is made like this. Here only the pairs are made, and between them the carry still ripples.

How it is built in WireWorld:

- Looking ahead needs the same signals at many places, and so wires that cross. In a chip they are on another layer and cost
  next to nothing. Here a pair needs seven crossings besides the ones in its half adders, and an adder without lookahead needs none.

- Three of them are in the way of the carry itself: it goes down across P0, G0 and P1 to the gates of the pair. It takes 45
  generations for all these elements. The ripple of the other adder goes through a crossing, an AND and an OR in each digit, and this
  is 46 for two of them. So the elements alone gain nothing. What gets shorter are the wires between them.

- The first part of a pair does not need any carry. All the pairs do it at the same time, and only the second parts stand in a
  row behind each other.

- Ripple is the adder without lookahead, but in two parts as well, or the comparison would not be fair. In the one of four_bits.py a full
  adder is a single element, and all its inputs have to come together. So its A and B wait for the carry before anything is done with them.
"""

from collections.abc import Callable
from functools import partial

from circuit import HalfAdder, alarm
from four_bits import BITS, RINGS, answer, put

from wirematrix import Circuit, Composite, Endpoint, Input, Output
from wirematrix.library import And, Cross, Or, Xor


def cross(upper: Endpoint, lower: Endpoint) -> tuple[Endpoint, Endpoint]:
    """Two wires change places. The first one of the result is the upper one, which was the lower one."""
    crossing = upper.circuit.add(Cross)
    upper >> crossing.A
    lower >> crossing.B
    return crossing.Z, crossing.Y


def gate(kind: type[And | Or | Xor], a: Endpoint, b: Endpoint) -> Endpoint:
    one = a.circuit.add(kind)
    a >> one.A
    b >> one.B
    return one.Y


def look_ahead(period: int | None = None) -> Circuit:
    circuit = Circuit('LookAhead', period=period)
    a0, b0, a1, b1 = (circuit.add_input(pin) for pin in ('A0', 'B0', 'A1', 'B1'))
    low, high = circuit.add(HalfAdder), circuit.add(HalfAdder)

    a0 >> low.A
    b0 >> low.B
    a1 >> high.A
    b1 >> high.B
    p0, g0, p1, g1 = low.Sum, low.Carry, high.Sum, high.Carry

    # P0, G0 and P1 go on at the top, and a copy of each one goes down to the gates.
    g0_on, p0_down = cross(p0, g0)
    p1_up, g0_down = cross(g0, p1)
    p1_on, p0_down = cross(p0_down, p1_up)
    p1_down, g0_down = cross(g0_down, p1)

    both = gate(And, p0_down, p1_down)
    generated = gate(Or, gate(And, g0_down, p1), g1)

    for signal, pin in ((p0, 'P0'), (g0_on, 'G0'), (p1_on, 'P1'), (both, 'P'), (generated, 'G')):
        signal >> circuit.add_output(pin)
    return circuit


def pair_sums(period: int | None = None) -> Circuit:
    circuit = Circuit('PairSums', period=period)
    carry_in, p0, g0, p1, p, g = (circuit.add_input(pin) for pin in ('CarryIn', 'P0', 'G0', 'P1', 'P', 'G'))
    low = circuit.add(HalfAdder)

    # The carry goes down to the gates of the pair.
    p0_on, down = cross(carry_in, p0)
    g0_on, down = cross(down, g0)
    p1_on, down = cross(down, p1)

    # The sums need the carry between the two digits. It is not used for the one that goes out.
    carry_in >> low.A
    p0_on >> low.B
    between = gate(Or, low.Carry, g0_on)
    high = gate(Xor, between, p1_on)

    carry = gate(Or, gate(And, down, p), g)

    for signal, pin in ((low.Sum, 'S0'), (high, 'S1'), (carry, 'Carry')):
        signal >> circuit.add_output(pin)
    return circuit


def digit_sum(period: int | None = None) -> Circuit:
    circuit = Circuit('DigitSum', period=period)
    carry_in, p, g = (circuit.add_input(pin) for pin in ('CarryIn', 'P', 'G'))
    half = circuit.add(HalfAdder)

    carry_in >> half.A
    p >> half.B
    half.Sum >> circuit.add_output('S')
    gate(Or, half.Carry, g) >> circuit.add_output('Carry')
    return circuit


def shapes(build: Callable[[int | None], Circuit]) -> list[Composite]:
    return [Composite(partial(build, period)) for period in (None, 4)]


class LookAhead:
    """What a pair of digits will do with a carry: G sends one out in any case, and P only when one comes in."""

    A0: Input
    B0: Input
    A1: Input
    B1: Input
    P0: Output
    G0: Output
    P1: Output
    P: Output
    G: Output

    shapes = shapes(look_ahead)

    def logic(self) -> None:
        self.P0, self.G0 = self.A0 != self.B0, self.A0 and self.B0
        self.P1 = self.A1 != self.B1
        self.P = self.P0 and self.P1
        self.G = self.A1 and self.B1 or self.P1 and self.G0


class PairSums:
    """The digits of a pair, and its carry, when the one that comes in is there."""

    CarryIn: Input
    P0: Input
    G0: Input
    P1: Input
    P: Input
    G: Input
    S0: Output
    S1: Output
    Carry: Output

    shapes = shapes(pair_sums)

    def logic(self) -> None:
        self.S0 = self.CarryIn != self.P0
        self.S1 = self.P1 != (self.G0 or self.P0 and self.CarryIn)
        self.Carry = self.G or self.P and self.CarryIn


class DigitSum:
    """The same for a single digit, without lookahead."""

    CarryIn: Input
    P: Input
    G: Input
    S: Output
    Carry: Output

    shapes = shapes(digit_sum)

    def logic(self) -> None:
        self.S = self.CarryIn != self.P
        self.Carry = self.G or self.P and self.CarryIn


def adder(name: str, ahead: bool, period: int | None = None, lamps: bool = False) -> Circuit:
    """A + B + CarryIn, with the pins of the adder in four_bits.py, with lookahead or without it."""

    def show(signal: Endpoint) -> Endpoint:
        return alarm(signal, RINGS) if lamps else signal

    circuit = Circuit(name, period=period)
    carry_in = circuit.add_input('CarryIn')
    pins: list[Endpoint] = [carry_in]

    def numbers(bit: int) -> list[Endpoint]:
        both = [circuit.add_input(f'{number}{bit}') for number in 'AB']
        pins.extend(both)
        return [show(pin) for pin in both]

    def result(signal: Endpoint, name: str) -> None:
        pins.append(circuit.add_output(name))
        show(signal) >> pins[-1]

    carry = show(carry_in)
    for bit in range(0, BITS, 2 if ahead else 1):
        if ahead:
            first, second = circuit.add(LookAhead), circuit.add(PairSums)
            for signal, pin in zip(numbers(bit) + numbers(bit + 1), ('A0', 'B0', 'A1', 'B1'), strict=True):
                signal >> getattr(first, pin)
            carry >> second.CarryIn
            for pin in ('P0', 'G0', 'P1', 'P', 'G'):
                getattr(first, pin) >> getattr(second, pin)
            result(second.S0, f'S{bit}')
            result(second.S1, f'S{bit + 1}')
        else:
            first, second = circuit.add(HalfAdder), circuit.add(DigitSum)
            for signal, pin in zip(numbers(bit), 'AB', strict=True):
                signal >> getattr(first, pin)
            carry >> second.CarryIn
            first.Sum >> second.P
            first.Carry >> second.G
            result(second.S, f'S{bit}')
        carry = second.Carry
    result(carry, 'Carry')

    if lamps:
        for pin in pins:
            circuit.add_label({'CarryIn': 'CIN', 'Carry': 'CARRY'}.get(pin.name, pin.name), pin)

    put(circuit, 15, 1)
    return circuit


circuits = [
    adder('Lookahead', ahead=True, lamps=True),
    adder('Ripple', ahead=False, lamps=True),
]

if __name__ == '__main__':
    circuits = answer('lookahead.py', circuits)
