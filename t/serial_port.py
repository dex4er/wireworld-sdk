import random
import re

from Pyjo.Test import *

from wirematrix import Circuit, SerialPort
from wirematrix.golly import find_bgolly
from wirematrix.library import FlipFlopT, Shift, Xor

engines = ['model', 'wireworld', *(['bgolly'] if find_bgolly() else [])]


def late(bits: int, period: int = 6) -> Circuit:
    """Nothing but a wait."""
    circuit = Circuit('Late', period=period)
    shift = circuit.add(Shift(bits, period))
    circuit.add_input('A') >> shift.A
    shift.Y >> circuit.add_output('Y')
    return circuit


def first(names: tuple[str, str, str] = ('A', 'Start', 'Y'), period: int = 6) -> Circuit:
    """The first bit of a message is changed."""
    circuit = Circuit('First', period=period)
    xor = circuit.add(Xor)
    data, start, out = names
    circuit.add_input(data) >> xor.A
    circuit.add_input(start) >> xor.B
    xor.Y >> circuit.add_output(out)
    return circuit


chance = random.Random(1)
MESSAGES = [b'Hello', b'', b'\0', b'\xff\xff', *(chance.randbytes(size) for size in (1, 7, 20))]

with subtest('Messages'):
    for engine in engines:
        for period in (4, 6):
            with SerialPort(late(5, period), late=5, engine=engine) as port:
                found = [port.send(message) for message in MESSAGES]
            is_deeply_ok(found, MESSAGES, f'the same comes back, every {period} generations in {engine}')
            with SerialPort(first(period=period), engine=engine) as port:
                found = [port.send(message) for message in MESSAGES]
            wanted = [bytes([message[0] ^ 1]) + message[1:] if message else b'' for message in MESSAGES]
            is_deeply_ok(found, wanted, f'a signal with the first bit of each, every {period} generations in {engine}')

with subtest('The state of the circuit'):
    # Each 1 turns it over, and the next message goes on with it.
    circuit = Circuit('Parity', period=6)
    flip = circuit.add(FlipFlopT)
    circuit.add_input('A') >> flip.T
    flip.Q >> circuit.add_output('Q')
    for engine in engines:
        with SerialPort(circuit, engine=engine) as port:
            is_deeply_ok([port.send(b'\1'), port.send(b'\0'), port.send(b'\1')], [b'\xfe', b'\xff', b'\1'], engine)

with subtest('Names'):
    with SerialPort(first(('D', 'Begin', 'Q')), data='D', start='Begin') as port:
        is_ok(port.send(b'\2'), b'\3', 'other ones')
    with SerialPort(first(('D', 'Begin', 'Q')), start='Begin') as port:
        is_ok(port.send(b'\2'), b'\3', 'the last one is clear')
    other = first(('D', 'Begin', 'Q'))
    for make, message in (
        (lambda: SerialPort(other), 'one input has to be chosen, there is D, Begin'),
        (lambda: SerialPort(other, start='C'), 'no input C, there is D, Begin'),
        (lambda: SerialPort(other, start='Begin', data='Begin'), 'no input Begin, there is D'),
        (lambda: SerialPort(other, start='Begin', out='Y'), 'no output Y, there is Q'),
    ):
        throws_ok(make, re.compile(f'First: {message}'), message)
    throws_ok(lambda: SerialPort(late(5), late=-1), re.compile('before the message'), 'an answer from the future')

with subtest('The end'):
    port = SerialPort(late(5), late=5)
    is_ok(port.send(b'a'), b'a', 'open')
    port.close()
    throws_ok(lambda: port.send(b'a'), re.compile('the port is closed'), 'closed')

done_testing()
