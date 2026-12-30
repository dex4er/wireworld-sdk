import re

from Pyjo.Test import *

from wireworld import Entity, Grid, Layout, RouteError, Wire
from wireworld.library import Xor
from wireworld.verify import VerifyError, check_entity, probe
from wireworld.wire import route


def error(make):
    try:
        check_entity(make)
    except VerifyError as e:
        return str(e)
    return None


with subtest("Shape made from a path"):
    wire = Wire([(5, 5), (6, 5), (7, 6), (8, 6)])
    shape = wire.element.variants[0]
    is_ok(shape.diagram(), "...+..\n.A#...\n...#Y.\n..+...", "diagram")
    is_ok(wire.at, (4, 4), "place of the diagram")
    is_deeply_ok(shape.delay, {"Y": 3}, "a diagonal step takes one generation too")

with subtest("Works as any other element"):
    for path in (
        [(0, 0), (1, 0)],
        [(x, 0) for x in range(9)],
        [(0, 0), (1, 1), (2, 2), (3, 2), (4, 1), (4, 0), (4, -1)],
    ):
        is_ok(error(lambda: Entity(Wire(path))), None, f"{len(path)} cells")
        found = probe(Wire(path).element.variants[0])
        is_deeply_ok((found.delay, found.period), ({"Y": len(path) - 1}, 3), "measured timing")

with subtest("Wrong paths"):
    for path in (
        [(0, 0), (2, 0)],
        [(0, 0), (1, 0), (1, 1)],
        [(0, 0), (1, 0), (0, 0)],
    ):
        throws_ok(lambda: Wire(path), re.compile("broken or touches itself"), str(path))

with subtest("Routing"):
    layout = Layout()
    layout.add(Grid({(0, 0): 3, (20, 6): 3}), set(), set())
    path = route(layout, (0, 0), (20, 6))
    is_ok(len(path) - 1, 20, "the shortest one")
    Wire(path)

    layout.add(Grid(), {(10, y) for y in range(6)}, set())
    path = route(layout, (0, 0), (20, 6))
    is_ok(path[10], (10, 6), "through the only gap in the reserved cells")
    layout.add(Grid(), {(10, 6)}, set())
    throws_ok(lambda: route(layout, (0, 0), (20, 6)), RouteError, "no way")

    xor = Entity(Xor).element.variants[0]
    layout = Layout()
    layout.add(Grid({(0, 2): 3, (20, 2): 3}), {(0, -9), (0, 9)}, set())
    layout.place(xor, 7, 0)
    path = route(layout, (0, 2), (20, 2))
    ok(not any((x + dx, y + dy) in xor.cells.map(lambda p: (p[0] + 7, p[1]))
               for x, y in path for dx in (-1, 0, 1) for dy in (-1, 0, 1)), "keeps apart")

done_testing()
