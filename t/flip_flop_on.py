from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.golly import find_bgolly
from wirematrix.library import FlipFlopD, FlipFlopJK, FlipFlopRS, FlipFlopT
from wirematrix.verify import ENGINES, check_entity

KINDS = (FlipFlopRS, FlipFlopD, FlipFlopT, FlipFlopJK)

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

for kind in KINDS:
    with subtest(kind.__name__):
        for state in (False, True):
            flip_flop = Entity(kind(state))
            flip_flop.logic()
            is_ok(flip_flop.output['Q'], state, f'{"on" if state else "off"} in the first slot')
        off, on = Entity(kind()).element.variants, Entity(kind(on=True)).element.variants
        is_ok(len(on), len(off), 'as many shapes')
        for one, other in zip(off, on, strict=True):
            assert one.period
            ok(one.cells.keys() == other.cells.keys(), f'the same cells, period {one.period.least}')
            ok(one.cells != other.cells, 'with other electrons')
            # A JK flip-flop is made of two, and one of them may have to go around twice.
            is_ok(other.cells.run(2 * one.period.least), other.cells, 'which stay as they are')
        for name, engine in engines.items():
            check_entity(lambda kind=kind: Entity(kind(on=True)), engine=engine)
            pass_ok(f'it works from there in {name}')

        circuit = Circuit('Kept')
        flip_flop = circuit.add(kind(on=True))
        for port in flip_flop.variant.inputs.copy():
            circuit.ground(flip_flop.ports[port])
        flip_flop.Q >> circuit.add_output('Q')
        simulation = circuit.simulate()
        simulation.run(120)
        ok(len(simulation.history['Q']) >= 8, 'a signal in each period, without any on the inputs')

done_testing()
