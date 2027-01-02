from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import Shift, Xor
from wirematrix.verify import ENGINES, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('Cells'):
    for bits, period in ((1, 4), (3, 4), (1, 6), (2, 6), (8, 6), (3, 7)):
        for name, engine in engines.items():
            check_entity(lambda bits=bits, period=period: Entity(Shift(bits, period)), engine=engine)
            pass_ok(f'{bits} bits every {period} generations in {name}')

with subtest('Logic'):
    shift = Shift(3, 6)
    seen: list[bool] = []
    for bit in (True, False, True, True, False, False, False):
        shift.A = bit
        shift.logic()
        seen.append(shift.Y)
    is_deeply_ok(seen, [False, False, False, True, False, True, True], 'each bit comes out 3 periods later')

with subtest('Wrong'):
    throws_ok(lambda: Shift(0, 6), ValueError, 'no bits')
    throws_ok(lambda: Shift(2, 2), ValueError, 'too fast')

with subtest('Circuit'):
    # A bit meets the one before it, so the output tells where the signal changes.
    circuit = Circuit('Change', period=6)
    a = circuit.add_input('A')
    shift = circuit.add(Shift(1, 6))
    xor = circuit.add(Xor)
    a >> shift.A
    a >> xor.A
    shift.Y >> xor.B
    xor.Y >> circuit.add_output('Y')
    for name, engine in engines.items():
        check_entity(lambda: circuit, engine=engine)
        pass_ok(f'the cells in {name}')
    delay = circuit.element.variants[0].delay['Y']
    simulation = circuit.simulate()
    for slot in (2, 3, 4):
        simulation.send('A', at=slot * 6)
    simulation.run(100)
    is_deeply_ok([(time - delay) // 6 for time in simulation.history['Y']], [2, 5], 'where it changes')

done_testing()
