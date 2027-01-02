import re
from collections.abc import Callable

from Pyjo.Test import *

from wirematrix import HEAD, Entity, Grid, Layout, RouteError, Wire
from wirematrix.library import Delay, Xor
from wirematrix.verify import VerifyError, check_entity, probe
from wirematrix.wire import Net, branch, lengthen, route


def error(make: Callable[[], Entity]) -> str | None:
    try:
        check_entity(make)
    except VerifyError as e:
        return str(e)
    return None


with subtest('Shape made from a path'):
    wire = Wire([(5, 5), (6, 5), (7, 6), (8, 6)])
    shape = wire.element.variants[0]
    is_ok(shape.diagram(), '..+.\nA#..\n..#Y\n.+..', 'diagram')
    is_ok(wire.at, (5, 4), 'place of the diagram')
    is_deeply_ok(shape.delay, {'Y': 3}, 'a diagonal step takes one generation too')

with subtest('Works as any other element'):
    for path in (
        [(0, 0), (1, 0)],
        [(x, 0) for x in range(9)],
        [(0, 0), (1, 1), (2, 2), (3, 2), (4, 1), (4, 0), (4, -1)],
    ):
        is_ok(error(lambda: Entity(Wire(path))), None, f'{len(path)} cells')
        found = probe(Wire(path).element.variants[0])
        is_deeply_ok((found.delay, found.period), ({'Y': len(path) - 1}, 3), 'measured timing')

with subtest('Wrong paths'):
    for path in (
        [(0, 0), (2, 0)],
        [(0, 0), (1, 0), (1, 1)],
        [(0, 0), (1, 0), (0, 0)],
    ):
        throws_ok(lambda: Wire(path), re.compile('broken or touches itself'), str(path))

with subtest('Routing'):
    layout = Layout()
    layout.add(Grid({(0, 0): 3, (20, 6): 3}), set(), set())
    path = route(layout, (0, 0), (20, 6))
    is_ok(len(path) - 1, 20, 'the shortest one')
    Wire(path)

    layout.add(Grid(), {(10, y) for y in range(6)}, set())
    path = route(layout, (0, 0), (20, 6))
    is_ok(path[10], (10, 6), 'through the only gap in the reserved cells')
    layout.add(Grid(), {(10, 6)}, set())
    throws_ok(lambda: route(layout, (0, 0), (20, 6)), RouteError, 'no way')

    xor = Entity(Xor).element.variants[0]
    layout = Layout()
    layout.add(Grid({(0, 2): 3, (20, 2): 3}), {(0, -9), (0, 9)}, set())
    layout.place(xor, 7, 0)
    path = route(layout, (0, 2), (20, 2))
    ok(
        not any(
            (x + dx, y + dy) in xor.cells.map(lambda p: (p[0] + 7, p[1]))
            for x, y in path
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
        ),
        'keeps apart',
    )

with subtest('Wires that part'):
    trunk = [(x, 0) for x in range(6)]
    net = Net([trunk, [*trunk[:3], (3, -1), (4, -2)]])
    layout = Layout()
    net.place(layout)
    heads = {p for p, state in Grid(layout.cells | {(0, 0): HEAD}).run(4).items() if state == HEAD}
    is_deeply_ok(heads, {(4, 0), (4, -2)}, 'a signal goes both ways')
    ok(layout.reserved, 'keeps others apart')
    throws_ok(lambda: Net([trunk, [*trunk[:3], (3, 1), (3, 2), (4, 3), (5, 2), (5, 1)]]), RouteError, 'a shortcut')
    throws_ok(lambda: Net([trunk, [(0, 0), (0, 1), (0, 2), (1, 2), (2, 1)]]), RouteError, 'wires that touch later')
    star = [(0, 0), (-1, 1), (1, 1), (0, 1), (0, 2)]
    throws_ok(lambda: Net([[star[0], p, star[4]] for p in star[1:4]]), re.compile('too many'), 'three heads')

    is_deeply_ok(net.electron(trunk, 2), ((2, 0), (1, 0)), 'electron on the shared part')
    is_deeply_ok(net.electron(trunk, 5), ((5, 0), (4, 0)), 'electron after it')
    throws_ok(lambda: net.electron(trunk, 3), re.compile('too close to where the wires part'), 'next to the other')

    layout = Layout()
    layout.add(Grid({(0, 0): 3, (20, 0): 3, (20, 12): 3}), set(), set())
    limits = (0, -9, 20, 20)
    trunk = route(layout, (0, 0), (20, 0), limits)
    late, early = (branch(layout, Net([trunk]), (20, 12), limits, early) for early in (False, True))
    is_deeply_ok((len(late), len(early)), (21, 21), 'as fast as a wire of its own')
    ok(late[7] in trunk and late[9] not in trunk, 'late')
    ok(early[1] not in trunk, 'early')

with subtest('Longer by a number of steps'):
    straight = [(x, 0) for x in range(12)]
    for extra in (1, 2, 5, 8, 31):
        path = lengthen(straight, extra, (0, -20, 11, 20)) or []
        is_ok(len(path) - len(straight), extra, f'{extra} steps')
        is_deeply_ok((path[0], path[-1]), ((0, 0), (11, 0)), 'the same ends')
    is_ok(lengthen(straight, 40, (0, -3, 11, 3)), None, 'no room within the limits')
    diagonal = [(i, i) for i in range(10)]
    for extra in (1, 4, 8):
        bent = lengthen(diagonal, extra, (0, 0, 9, 9)) or []
        is_ok(len(bent) - len(diagonal), extra, f'{extra} steps of a diagonal wire around a corner')
        Wire(bent)
    blocked = {(x, y) for x in range(12) for y in range(-9, 0)}
    path = lengthen(straight, 4, (0, -9, 11, 9), blocked) or []
    ok(path and not blocked & set(path), 'keeps out of blocked cells')

with subtest('Delay'):
    for generations in (1, 2, 5, 6, 7, 8, 20, 53):
        delay = Delay(generations)
        shape = delay.element.variants[0]
        is_deeply_ok(shape.delay, {'Y': generations}, f'delay of {generations}')
        is_ok(error(lambda: Entity(Delay(generations))), None, 'works')
    is_ok(Delay(5).element.name, 'Delay', 'name')
    throws_ok(lambda: Delay(0), re.compile('at least 1'), 'nothing to delay')

done_testing()
