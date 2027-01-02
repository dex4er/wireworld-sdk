import re

from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import BitSequence, Clock, Memory, Xor
from wirematrix.verify import ENGINES, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}


def played(sequence: BitSequence, count: int) -> str:
    """What its logic gives on Q, period by period."""
    seen = ''
    for _ in range(count):
        sequence.logic()
        seen += '01'[sequence.Q]
    return seen


with subtest('Data'):
    is_ok(played(BitSequence(11, 5, 6), 10), '1101011010', 'a number from the lowest bit, and again')
    is_ok(played(BitSequence([True, False, False, True], 4, 6), 4), '1001', 'bits as they are')
    is_ok(played(BitSequence([1, 1], 4, 6), 8), '11001100', 'silence at the end')
    is_ok(played(BitSequence(b'\x01\x80', 20, 6), 20), '1000000000000001' + '0000', 'bytes')
    is_ok(played(BitSequence([3, 0, 5], 12, 6, width=4), 12), '110000001010', 'numbers')
    is_ok(played(BitSequence(b'\3\1', 8, 6, width=4), 8), '11001000', 'half bytes')
    is_ok(played(BitSequence((place % 2 for place in range(4)), 4, 6), 4), '0101', 'from a generator')
    is_ok(BitSequence([], 4, 6).number, 0, 'nothing at all')

with subtest('The cells of a Memory'):
    for period in (4, 6):
        ours, other = (kind(0b10110010, 8, period, tap=9) for kind in (BitSequence, Memory))
        is_ok(ours.element.name, 'BitSequence', 'the name')
        is_deeply_ok(ours.element.variants, other.element.variants, f'a bit every {period} generations')
        for name, engine in engines.items():
            check_entity(lambda: Entity(BitSequence(b'Hi', 16, period, tap=9)), engine=engine)
            pass_ok(f'works in {name}')

with subtest('With a clock'):
    for period in (4, 6):
        # The first bit of each round is changed.
        circuit = Circuit('First')
        data, first = circuit.add(BitSequence(b'\x52', 8, period)), circuit.add(Clock(8 * period, pace=period))
        xor = circuit.add(Xor)
        data.Q >> xor.A
        first.Y >> xor.B
        xor.Y >> circuit.add_output('Y')
        delay = circuit.element.variants[0].delay['Y']
        simulation = circuit.simulate()
        simulation.run(24 * period + delay)
        bits = [(8 + bit) * period + delay in simulation.history['Y'] for bit in range(8)]
        is_ok(sum(on << bit for bit, on in enumerate(bits)), 0x53, f'both begin together, every {period} generations')
        for name, engine in engines.items():
            check_entity(lambda: circuit, engine=engine)
            pass_ok(f'works in {name}')

with subtest('Wrong ones'):
    throws_ok(lambda: BitSequence(b'Hi', 12, 6), re.compile('does not fit into 12 bits'), 'too many bytes')
    throws_ok(lambda: BitSequence([1, 2], 8, 6), re.compile('2 does not fit into 1 bits'), 'not a bit')
    throws_ok(lambda: BitSequence([1, 16], 8, 6, width=4), re.compile('16 does not fit into 4 bits'), 'too large')
    throws_ok(lambda: BitSequence([-1], 8, 6, width=4), re.compile('-1 does not fit'), 'negative')

done_testing()
