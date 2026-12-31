import random
from collections.abc import Callable, Iterator
from unittest import mock

from Pyjo.File import curfile
from Pyjo.Test import *

from wireworld import HEAD, Circuit, Entity, Stream
from wireworld.golly import Session, find_bgolly
from wireworld.library import Demultiplexer
from wireworld.project import load_circuits, load_module
from wireworld.stream import STREAM_ENGINES
from wireworld.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'one-wire')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

with subtest('Demultiplexer in a circuit'):
    shapes = Entity(Demultiplexer).element.variants
    ok(not any(shape.clocked for shape in shapes), 'no clock inside')
    for period, number in ((4, 1), (6, 0)):
        circuit = Circuit('Sent', period=period)
        switch = circuit.add(Demultiplexer)
        for name in ('A', 'S'):
            circuit.add_input(name) >> switch.ports[name]
        for name in ('Y', 'Z'):
            switch.ports[name] >> circuit.add_output(name)
        for name, engine in engines.items():
            check_entity(lambda circuit=circuit: circuit, engine=engine)
            pass_ok(f'period {period}, the cells in {name}')
        ok(switch.variant == shapes[number], f'the shape for {period} is chosen')

module = load_module(EXAMPLE.child('circuit.py'))
talk = load_module(EXAMPLE.child('talk.py'))

with subtest('example/one-wire/circuit.py'):
    is_deeply_ok([circuit.name for circuit in load_circuits(EXAMPLE.child('circuit.py'))], ['OneWire'], 'circuits')
    for name, engine in engines.items():
        check_entity(lambda: module.circuit, engine=engine)
        pass_ok(f'the cells in {name}')
    wanted = [module.MORSE[letter].ljust(module.DOTS, '.') for letter in module.LETTERS]
    is_deeply_ok(module.received(module.circuit), wanted, 'each letter comes to its lamp')
    near, far = (part for part in module.circuit.parts if part.name in ('Sender', 'Receiver'))
    is_ok(near.Y.at[1], far.A.at[1], 'the wire is straight')
    is_ok(near.variant.delay['Y'] + far.A.at[0] - near.Y.at[0], module.WAY * module.STEP, 'and as long as it should be')

with subtest('The lamps at the right'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    shape = module.circuit.element.variants[0]
    session = Session(shape.cells)
    start = 2 * module.ROUND + min(shape.delay.values())
    session.run(start, [], [])
    lamps = [
        [(x, y) for x, y in shape.cells if port.at[0] - 21 <= x < port.at[0] - 5 and port.at[1] < y < port.at[1] + 18]
        for port in shape.outputs.values()
    ]
    points = [point for lamp in lamps for point in lamp]
    # How many electrons are in each lamp, in each generation of a round.
    lights: list[list[int]] = [[] for _ in lamps]
    for _ in range(module.ROUND):
        states = iter(session.run(1, [], points))
        for lamp, light in zip(lamps, lights, strict=True):
            light.append(sum(next(states) == HEAD for _ in lamp))
    session.close()
    dot = module.DOT * module.STEP
    for letter, light in zip(module.LETTERS, lights, strict=True):
        # Whether it is dark at least once in each quarter of a dot. A lamp goes dark some time after the last signal.
        quarters = ''.join(
            '#' if min(light[place : place + dot // 4]) else '.' for place in range(0, len(light), dot // 4)
        )
        parts = [len(part) for part in quarters.split('.') if part]
        signs = [len(part) for part in module.MORSE[letter].split('.')]
        ok(len(parts) == len(signs), f'{letter} has {len(signs)} parts with darkness between them')
        is_deeply_ok([part > 8 for part in parts], [sign == 3 for sign in signs], 'the dashes are long')


def crowd(circuit: Circuit, engine: str, turns: list[list[bool]]) -> list[list[bool]]:
    """What comes out for the signals of each turn, when each of them stays for a whole one."""

    def signals() -> Iterator[dict[str, bool]]:
        for turn in turns:
            for _ in turn:
                yield {f'D{number}': on for number, on in enumerate(turn)}

    answers = list(Stream(circuit, engine=engine).answers(signals()))
    return [
        [any(answer[f'Y{number}'] for answer in answers[place : place + 4]) for number in range(4)]
        for place in range(0, len(answers), 4)
    ]


with subtest('Four calls at once'):
    rng = random.Random(1)
    turns = [[rng.random() < 0.5 for _ in range(4)] for _ in range(100)]
    for engine in STREAM_ENGINES:
        if engine == 'bgolly' and not find_bgolly():
            continue
        is_deeply_ok(crowd(talk.line('Line'), engine, turns), turns, f'random signals in {engine}')

with subtest('Counters that are not in step'):
    receiver: Callable[[int], Circuit] = talk.receiver

    def behind(late: int) -> Circuit:
        return receiver(late + 1)

    single = [[number == call for number in range(4)] for call in range(4)]
    with mock.patch.object(talk, 'receiver', behind):
        found = crowd(talk.line('Late'), 'model', [turn for turn in single for _ in range(3)])
    got = [{number for number in range(4) if turn[number]} for turn in found[1::3]]
    is_deeply_ok(got, [{(call - 1) % 4} for call in range(4)], 'each call goes to a neighbour')

done_testing()
