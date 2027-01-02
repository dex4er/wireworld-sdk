"""The circuit that sends a packet back to where it came from, while its bits go by.

A server of the echo protocol gives back whatever it gets. The data stay as they are, and only the addresses change their places: the source becomes the destination, and the destination the source. With UDP
there are two pairs of them, one in the header of IP and one in the header of UDP right behind it:

    bits          header   what
      0 to  95    IP       version, length, time to live, protocol, checksum
     96 to 127    IP       address of the source
    128 to 159    IP       address of the destination
    160 to 175    UDP      port of the source
    176 to 191    UDP      port of the destination
    192 and on    UDP      length, checksum, data

Both headers have a checksum, and it covers the addresses too. But a sum does not depend on the order of what is added, so both are right as they are, and the circuit has nothing to calculate.

What comes one bit after another cannot be swapped by crossing two wires, as here the order in time has to change: the second word has to leave before the first one. Multiplexers could do it, with
one way that waits for two words and another one that does not wait at all, each open at a time of its own. This circuit has a simpler way, the swap with XOR, which programmers know as a trick to swap two variables without a third one:

    difference      D  = first xor second
    first  xor D       = second
    second xor D       = first

A shift register holds the first word until the second one comes. At that moment both are there, bit by bit, and a gate makes their difference. It changes the first word at once, as this one is just leaving. Then it waits in
another shift register, as long as a word, and changes the second one too.

How it is built in WireWorld:

- A flip-flop opens the gate for the difference only while the second word comes in. At any other time nothing gets through, and a bit that meets nothing in the XOR stays as it is. So the rest of the packet, of any length,
  only passes the shift register.

- There are two such stages in a row, one for the addresses of 32 bits and one for the ports of 16. Each of them makes the packet late by one word, so the reply leaves 48 periods after the packet.

- All four moments come from one signal, the one on Start. A row of shift registers makes it late by 128, 160, 208 and 224 periods. The second stage gets its two later than the table says, by the 32 periods that the packet
  spends in the first one.

- A signal in a shift register is nothing but an electron on a long folded wire, so the largest one is the one that waits for 128 periods, and it holds only a single electron then.

- No wire crosses another one. The packet goes along the top, from one stage to the next one, and the moments come from below.
"""

from wirematrix import Circuit
from wirematrix.library import And, FlipFlopRS, Or, Shift, Xor

STEP = 6
ADDRESS, PORT = 32, 16
# Where the addresses begin in the packet.
ADDRESSES = 96
# How many periods later the reply leaves.
LATE = ADDRESS + PORT


def swap_addresses() -> Circuit:
    """Y gives the bits of A 32 periods later. The two words of 32 bits change their places when On comes with the first bit of the second one, and Off right behind its last bit."""
    circuit = Circuit('SwapAddresses', period=STEP)
    packet = circuit.add_input('A', at=(0, 27))
    on = circuit.add_input('On', at=(10, 39), facing='S')
    off = circuit.add_input('Off', at=(18, 39), facing='S')
    late = circuit.add(Shift(ADDRESS, STEP), at=(2, 0), orientation='m90')
    differ = circuit.add(Xor, at=(24, 7))
    window = circuit.add(FlipFlopRS, at=(9, 28), orientation='m90')
    gate = circuit.add(And, at=(31, 29))
    again = circuit.add(Shift(ADDRESS, STEP), at=(32, 5))
    both = circuit.add(Or, at=(49, 27))
    change = circuit.add(Xor, at=(55, 17), orientation='m270')

    packet >> late.A
    packet >> differ.B
    late.Y >> differ.A
    on >> window.S
    off >> window.R
    differ.Y >> gate.A
    window.Q >> gate.B
    gate.Y >> again.A
    gate.Y >> both.B
    again.Y >> both.A
    late.Y >> change.B
    both.Y >> change.A
    change.Y >> circuit.add_output('Y', at=(60, 26))

    circuit.add_label('32', late)
    circuit.add_label('32', again)
    return circuit


def swap_ports() -> Circuit:
    """The same for two words of 16 bits, 16 periods later."""
    circuit = Circuit('SwapPorts', period=STEP)
    packet = circuit.add_input('A', at=(0, 26))
    on = circuit.add_input('On', at=(3, 36), facing='S')
    off = circuit.add_input('Off', at=(22, 36), facing='S')
    late = circuit.add(Shift(PORT, STEP), at=(1, 0), orientation='r270')
    differ = circuit.add(Xor, at=(19, 6), orientation='r270')
    window = circuit.add(FlipFlopRS, at=(6, 20), orientation='m180')
    gate = circuit.add(And, at=(18, 18), orientation='m270')
    again = circuit.add(Shift(PORT, STEP), at=(32, 20), orientation='m90')
    both = circuit.add(Or, at=(33, 16), orientation='m180')
    change = circuit.add(Xor, at=(36, 12), orientation='m180')

    packet >> late.A
    packet >> differ.B
    late.Y >> differ.A
    on >> window.S
    off >> window.R
    differ.Y >> gate.B
    window.Q >> gate.A
    gate.Y >> again.A
    gate.Y >> both.B
    again.Y >> both.A
    late.Y >> change.B
    both.Y >> change.A
    change.Y >> circuit.add_output('Y', at=(48, 19))

    circuit.add_label('16', late)
    circuit.add_label('16', again)
    return circuit


def echo() -> Circuit:
    """A gets the bits of a packet, Start a signal with the first one, and Y gives the reply 48 periods later."""
    circuit = Circuit('Echo', period=STEP)
    packet = circuit.add_input('A', at=(0, 43))
    start = circuit.add_input('Start', at=(0, 104))
    addresses = circuit.add(swap_addresses(), at=(14, 0))
    ports = circuit.add(swap_ports(), at=(76, 5))
    # From the start of the packet to its second address, to the end of it, and the same for the ports.
    second_address = circuit.add(Shift(ADDRESSES + ADDRESS, STEP), at=(3, 60))
    after_addresses = circuit.add(Shift(ADDRESS, STEP), at=(48, 75), orientation='r270')
    second_port = circuit.add(Shift(ADDRESS + PORT, STEP), at=(69, 58), orientation='m270')
    after_ports = circuit.add(Shift(PORT, STEP), at=(104, 57), orientation='r90')

    start >> second_address.A
    second_address.Y >> after_addresses.A
    after_addresses.Y >> second_port.A
    second_port.Y >> after_ports.A
    packet >> addresses.A
    second_address.Y >> addresses.On
    after_addresses.Y >> addresses.Off
    addresses.Y >> ports.A
    second_port.Y >> ports.On
    after_ports.Y >> ports.Off
    ports.Y >> circuit.add_output('Y', at=(124, 26))

    circuit.add_label('128', second_address)
    circuit.add_label('32', at=(56, 98), of=after_addresses)
    circuit.add_label('48', second_port)
    circuit.add_label('16', after_ports)
    return circuit
