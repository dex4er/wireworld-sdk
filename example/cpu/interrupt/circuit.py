"""Four devices call for attention, and a display shows which one is heard: always the one with the highest number.

A processor does one thing after another, and the world around it does not wait: a key is pressed, a disk has found what was asked for, a clock ticks. So each of
these devices has a wire to call the processor, and a call is an interrupt. The processor leaves what it is doing, asks who it was, does what is needed, and goes back.

Two may call at the same time, and while one is heard, another one may come. So the calls have priorities. The circuit that finds the most important one
is a priority encoder. It gives the number of the device, and one more signal, CALL, when there is anybody at all.

    device 3 --(lamp)--> +----------+
    device 2 --(lamp)--> | priority |--> number ----> display
    device 1 --(lamp)--> | encoder  |
    device 0 --(lamp)--> +----------+--> CALL (lamp) --> V

Here the devices are played by a counter, so that each way to call together comes once in 16 ticks. The bit that changes the most often is the device 3:

    device 3   . # . # . # . # . # . # . # . #
    device 2   . . # # . . # # . . # # . . # #
    device 1   . . . . # # # # . . . . # # # #
    device 0   . . . . . . . . # # # # # # # #
    display    0 3 2 3 1 3 2 3 0 3 2 3 1 3 2 3
    CALL       . # # # # # # # # # # # # # # #

This is how priorities are given in real systems too. Who calls often needs a short time and cannot wait, as the next call is near. Who calls rarely has time. The display
tells the story of an interrupt again and again: 2 is heard, 3 comes in between, and then it is the turn of 2 again, or of 1, which has been waiting.

There are two kinds of 0. In the first tick nobody calls, and the lamp of CALL is dark. In the ninth one it is the device 0. The display is the same, so a processor looks at V first.

How it is built in WireWorld:

- A call is not a single electron, but one in each period as long as the device wants something. So the encoder needs no memory: what it says is right in each period.

- The signals of the four devices have to come to the encoder together. The counter is a chain, and its last bit is the slowest one, so the wires of the others are longer. The
  loops that hang below the lamps are for that.

- No wires cross. The bits of the counter stand in the order of the inputs of the encoder, and it gives the low bit of the number at the side where the display wants it.

- The display looks at the number by itself, every 96 generations. A tick is 8 times as long, so it is always at the same point of its round when the number changes. The clock
  starts a few periods late, which puts the change where the display does not look.

- A number below 4 has only two bits. The other two inputs of the display have no wires at all. Where nothing comes in, there is always a 0.
"""

from wirematrix import Circuit
from wirematrix.library import And, Clock, FlipFlopT, Lamp, PriorityEncoder, SevenSegment

DEVICES = 4
# The distance between two signals.
STEP = 6
# The time until the next call comes or goes, in generations. The display looks at the number 8 times in it.
TICK = 8 * 16 * STEP
# How many periods after the start the first tick comes.
LATE = 6


def interrupt(name: str) -> Circuit:
    """The clock and the devices at the top, the encoder below them, and the display at the bottom."""
    circuit = Circuit(name)
    clock = circuit.add(Clock(TICK, first=LATE * STEP, pace=STEP), at=(116, -107), orientation='m90')
    encoder = circuit.add(PriorityEncoder, at=(35, -53), orientation='r90')
    display = circuit.add(SevenSegment, at=(0, 0))

    # The devices, from the right to the left. Each one changes when all the ones before it call.
    change = clock.Y
    for number in reversed(range(DEVICES)):
        x = 19 + number * 24
        device = circuit.add(FlipFlopT, at=(x, -99), orientation='r90')
        lamp = circuit.add(Lamp(2), at=(x - 13, -88), orientation='r90')

        change >> device.T
        device.Q >> lamp.A
        lamp.Y >> encoder.ports[f'D{number}']

        if number:
            gate = circuit.add(And, at=(x - 11, -99), orientation='m0')

            change >> gate.A
            device.Q >> gate.B
            change = gate.Y

        circuit.add_label(str(number), lamp)

    # What the processor gets.
    encoder.A0 >> display.B1
    encoder.A1 >> display.B2
    circuit.ground(display.B4)
    circuit.ground(display.B8)

    call = circuit.add(Lamp(2), at=(10, -38), orientation='r90')
    end = circuit.add_output('V', at=(0, -27), facing='W')

    encoder.V >> call.A
    call.Y >> end

    circuit.add_label('CALL', call)
    circuit.add_label('CLOCK', clock)
    circuit.add_label('V', end)
    return circuit


circuit = interrupt('Interrupt')
