from itertools import product

from Pyjo.Test import *

from wireworld import Circuit, Entity
from wireworld.golly import find_bgolly
from wireworld.library import Delay, Or, Xor
from wireworld.project import LIBRARY, find_file, load_class
from wireworld.verify import ENGINES, check_entity

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('Definitions'):
    for file in LIBRARY.list().grep(lambda file: file.extname == 'yaml'):
        name = Entity(load_class(file, file.basename('.yaml').removesuffix('_gate').capitalize())).element.name
        is_ok(find_file(name), file, f'{name} is found by its name')
        for engine in engines:
            check_entity(lambda: Entity(load_class(file, name)), engine=ENGINES[engine])
            pass_ok(f'{name} in {engine}')

with subtest('Tables of truth'):
    for gate, table in ((Or, [False, True, True, True]), (Xor, [False, True, True, False])):
        entity = Entity(gate)
        found: list[bool] = []
        for a, b in product((False, True), repeat=2):
            entity.input.update(A=a, B=b)
            entity.logic()
            found.append(entity.output['Y'])
        is_deeply_ok(found, table, gate.__name__)

with subtest('Or in circuits'):

    def either() -> Circuit:
        """A or B or C, with the result on two outputs."""
        circuit = Circuit('Either')
        first, second = circuit.add(Or), circuit.add(Or)
        for name, port in (('A', first.A), ('B', first.B), ('C', second.B)):
            circuit.add_input(name) >> port
        first.Y >> second.A
        for name in 'YZ':
            second.Y >> circuit.add_output(name)
        return circuit

    def echo() -> Circuit:
        """Two signals for each one."""
        circuit = Circuit('Echo')
        gate, delay = circuit.add(Or), circuit.add(Delay(9))
        source = circuit.add_input('A')
        source >> gate.A
        source >> delay.A
        delay.Y >> gate.B
        gate.Y >> circuit.add_output('Y')
        return circuit

    is_ok(either().element.variants[0].period, 3, 'as fast as a wire')
    for make in (either, echo):
        for engine in engines:
            check_entity(make, engine=ENGINES[engine])
            pass_ok(f'{make.__name__} in {engine}')

done_testing()
