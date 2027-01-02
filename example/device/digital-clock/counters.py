"""The counters of a digital clock: one that goes to 9, one that goes to 5, and one for the hours, which goes to 23.

A counter of bits is a row of T flip-flops. Each one turns over when all the bits before it go from 1 to 0, and that is its carry. Left alone,
four bits go on to 15. A clock needs other ends, so each counter has a few gates that send a carry another way at the right moment.

Each signal on T is one step. C gives the carry to the next counter, and the other outputs are the bits of the digit.

How they are built in WireWorld:

- The last bit of each digit is a JK flip-flop, as it goes on with one signal and off with another one. All the others only turn over.

- A flip-flop shows its old state in the period in which the signal comes. So the gates still see the last number of a round, 9, 5 or 23, and can
  tell by it where the signal has to go.

- The wire of the last bit comes back to the gates at the left, and it goes around the whole counter. Every carry to the outside has to
  cross it. With Cross alone the circuit would wait for itself: the crossing would need the carry, and the carry needs what crosses it. So the carry
  waits for one period in a Shift. What crosses then are signals of two different moments.

- The carry leaves at the left, where the next digit is, and the signal to count comes from the right. This is one more crossing.
"""

from wirematrix import Circuit, Endpoint
from wirematrix.library import And, Cross, CrossAnd, FlipFlopJK, FlipFlopT, Nimply, Shift

# The distance between two signals.
STEP = 6
# The places of the bits of a digit, as the display needs them.
BITS = {1: 29, 2: 68, 4: 107, 8: 146}


def outputs(circuit: Circuit, name: str, left: int, weights: tuple[int, ...]) -> dict[int, Endpoint]:
    return {
        weight: circuit.add_output(f'{name}{weight}', at=(left + BITS[weight], 0), facing='S') for weight in weights
    }


def units(digit: int) -> Circuit:
    """From 0 to 9. After 9, which is 1001, the bit of 8 has to go off, and the one of 2 must not go on.

    A CrossAnd sends the carry of the first bit to K of the last one when that one is on, and a Nimply lets it go to the bit of 2
    when it is not.
    """
    circuit = Circuit('Units', period=STEP)
    tick = circuit.add_input('T', at=(48, -118), facing='N')
    carry = circuit.add_output('C', at=(34, -118), facing='N')
    one, two, four, eight = outputs(circuit, 'B', 0, (1, 2, 4, 8)).values()

    bit_1 = circuit.add(FlipFlopT(bool(digit & 1)), at=(43, -10), orientation='r270')
    carry_1 = circuit.add(And, at=(32, -62))
    last = circuit.add(CrossAnd, at=(50, -55), orientation='m270')
    on = circuit.add(Nimply, at=(57, -35), orientation='m90')
    bit_2 = circuit.add(FlipFlopT(bool(digit & 2)), at=(63, -27), orientation='r180')
    carry_2 = circuit.add(And, at=(77, -24))
    bit_4 = circuit.add(FlipFlopT(bool(digit & 4)), at=(82, -12), orientation='m270')
    carry_4 = circuit.add(And, at=(98, -24))
    bit_8 = circuit.add(FlipFlopJK(bool(digit & 8)), at=(114, -21), orientation='m180')
    back = circuit.add(Cross, at=(42, -96), orientation='m90')
    later = circuit.add(Shift(1, STEP), at=(64, -52), orientation='r180')
    enter = circuit.add(Cross, at=(31, -112), orientation='m0')

    tick >> enter.A
    enter.Y >> bit_1.T
    bit_1.Q >> one
    enter.Y >> carry_1.A
    bit_1.Q >> carry_1.B
    carry_1.Y >> on.A
    carry_1.Y >> last.B
    last.Z >> on.B
    on.Y >> bit_2.T
    bit_2.Q >> two
    on.Y >> carry_2.A
    bit_2.Q >> carry_2.B
    carry_2.Y >> bit_4.T
    bit_4.Q >> four
    carry_2.Y >> carry_4.A
    bit_4.Q >> carry_4.B
    carry_4.Y >> bit_8.J
    bit_8.Q >> eight

    # The end of a round: to the last bit, and to the next counter.
    last.Y >> bit_8.K
    last.Y >> later.A
    later.Y >> back.B
    bit_8.Q >> back.A
    back.Y >> last.A
    back.Z >> enter.B
    enter.Z >> carry

    for weight, bit in {1: bit_1, 2: bit_2, 4: bit_4, 8: bit_8}.items():
        circuit.add_label(str(weight), bit)
    return circuit


def tens(digit: int) -> Circuit:
    """From 0 to 5. It is the same with a bit less: after 5, which is 101, the bit of 4 goes off, and the one of 2 does not go on."""
    circuit = Circuit('Tens', period=STEP)
    tick = circuit.add_input('T', at=(37, -118), facing='N')
    carry = circuit.add_output('C', at=(33, -118), facing='N')
    one, two, four = outputs(circuit, 'B', 0, (1, 2, 4)).values()

    bit_1 = circuit.add(FlipFlopT(bool(digit & 1)), at=(69, -25), orientation='r270')
    carry_1 = circuit.add(And, at=(47, -89))
    last = circuit.add(CrossAnd, at=(69, -74), orientation='m270')
    on = circuit.add(Nimply, at=(67, -47), orientation='m180')
    bit_2 = circuit.add(FlipFlopT(bool(digit & 2)), at=(78, -11), orientation='r270')
    carry_2 = circuit.add(And, at=(77, -36))
    bit_4 = circuit.add(FlipFlopJK(bool(digit & 4)), at=(84, -24), orientation='m270')
    back = circuit.add(Cross, at=(49, -113), orientation='m0')
    later = circuit.add(Shift(1, STEP), at=(94, -65), orientation='m180')
    enter = circuit.add(Cross, at=(36, -117), orientation='m0')

    tick >> enter.A
    enter.Y >> bit_1.T
    bit_1.Q >> one
    enter.Y >> carry_1.A
    bit_1.Q >> carry_1.B
    carry_1.Y >> on.A
    carry_1.Y >> last.B
    last.Z >> on.B
    on.Y >> bit_2.T
    bit_2.Q >> two
    on.Y >> carry_2.A
    bit_2.Q >> carry_2.B
    carry_2.Y >> bit_4.J
    bit_4.Q >> four

    # The end of a round: to the last bit, and to the next counter.
    last.Y >> bit_4.K
    last.Y >> later.A
    later.Y >> back.B
    bit_4.Q >> back.A
    back.Y >> last.A
    back.Z >> enter.B
    enter.Z >> carry

    for weight, bit in {1: bit_1, 2: bit_2, 4: bit_4}.items():
        circuit.add_label(str(weight), bit)
    return circuit


def hours(hour: int) -> Circuit:
    """From 0 to 23, with the bits of both digits. The units go to 9 as the ones of the minutes, and after 23 all the bits are 0.

    At 23 the units are 3, and a usual step would make a 4 of them: the bits of 1 and of 2 go off, and the carry of the bit of 2 turns the next one on.
    Only this last thing is wrong. So a Nimply stops that carry when the tens are 2. The same carry goes to K of the tens as well, and they are 0
    again. It comes there also after 3, 7, 13 and 17, but then the bit is off anyway.

    For this the tens and the units have to know of each other. Both wires between them go across the wires of the bits of 1 and of 2, and
    these are the four crossings.
    """
    circuit = Circuit('Hours', period=STEP)
    low, high = hour % 10, hour // 10
    tick = circuit.add_input('T', at=(214, -130), facing='N')
    one, two, four, eight = outputs(circuit, 'B', 192, (1, 2, 4, 8)).values()
    ten, twenty = outputs(circuit, 'A', 0, (1, 2)).values()

    bit_1 = circuit.add(FlipFlopT(bool(low & 1)), at=(207, -75))
    carry_1 = circuit.add(And, at=(226, -101))
    last = circuit.add(CrossAnd, at=(244, -104), orientation='m270')
    on = circuit.add(Nimply, at=(260, -83), orientation='m90')
    bit_2 = circuit.add(FlipFlopT(bool(low & 2)), at=(270, -81), orientation='m270')
    carry_2 = circuit.add(And, at=(274, -92))
    go_on = circuit.add(Nimply, at=(291, -64))
    bit_4 = circuit.add(FlipFlopT(bool(low & 4)), at=(310, -59))
    carry_4 = circuit.add(And, at=(310, -83))
    bit_8 = circuit.add(FlipFlopJK(bool(low & 8)), at=(320, -72), orientation='m270')
    back = circuit.add(Cross, at=(236, -122), orientation='m0')
    later = circuit.add(Shift(1, STEP), at=(257, -114), orientation='m90')
    bit_10 = circuit.add(FlipFlopT(bool(high & 1)), at=(26, -88), orientation='m180')
    carry_10 = circuit.add(And, at=(50, -102))
    bit_20 = circuit.add(FlipFlopJK(bool(high & 2)), at=(62, -65), orientation='m270')
    # The carry of the bit of 2 goes to the left across both wires, and the bit of 20 to the right.
    left_1 = circuit.add(Cross, at=(201, -49), orientation='m180')
    left_2 = circuit.add(Cross, at=(250, -62), orientation='m270')
    right_1 = circuit.add(Cross, at=(227, -33))
    right_2 = circuit.add(Cross, at=(251, -29))
    enter = circuit.add(Cross, at=(200, -128), orientation='m0')

    tick >> enter.A
    enter.Y >> bit_1.T
    enter.Y >> carry_1.A
    bit_1.Q >> carry_1.B
    carry_1.Y >> on.A
    carry_1.Y >> last.B
    last.Z >> on.B
    on.Y >> bit_2.T
    on.Y >> carry_2.A
    bit_2.Q >> carry_2.B

    # After 23 the tens go off.
    bit_2.Q >> left_2.A
    carry_2.Y >> left_2.B
    bit_1.Q >> left_1.A
    left_2.Z >> left_1.B
    left_1.Z >> bit_20.K

    # And the bit of 4 does not go on.
    left_1.Y >> right_1.A
    bit_20.Q >> right_1.B
    left_2.Y >> right_2.A
    right_1.Z >> right_2.B
    right_1.Y >> one
    right_2.Y >> two
    carry_2.Y >> go_on.A
    right_2.Z >> go_on.B

    go_on.Y >> bit_4.T
    bit_4.Q >> four
    go_on.Y >> carry_4.A
    bit_4.Q >> carry_4.B
    carry_4.Y >> bit_8.J
    bit_8.Q >> eight

    # After 9, and after 19, the next ten begins.
    last.Y >> bit_8.K
    last.Y >> later.A
    later.Y >> back.B
    bit_8.Q >> back.A
    back.Y >> last.A
    back.Z >> enter.B
    enter.Z >> bit_10.T
    bit_10.Q >> ten
    enter.Z >> carry_10.A
    bit_10.Q >> carry_10.B
    carry_10.Y >> bit_20.J
    bit_20.Q >> twenty

    for weight, bit in {1: bit_1, 2: bit_2, 4: bit_4, 8: bit_8, 10: bit_10, 20: bit_20}.items():
        circuit.add_label(str(weight), bit)
    return circuit
