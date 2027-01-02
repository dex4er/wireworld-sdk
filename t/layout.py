import re

from Pyjo.Test import *

from wirematrix import HEAD, CollisionError, Entity, Grid, Layout, Wire
from wirematrix.grid import Point
from wirematrix.library import Xor

xor = Entity(Xor).element.variants[0]

with subtest('Collisions'):

    def place_wire(*path: Point) -> None:
        wire = Wire(list(path))
        layout.place(wire.element.variants[0], *wire.at)

    layout = Layout()
    layout.place(xor)
    place_wire((6, 2), (7, 2), (8, 2))
    is_ok(len(layout.cells), len(xor.cells) + 2, 'the wire shares only the port')
    throws_ok(lambda: place_wire((0, 0)), CollisionError, 'reserved cell')
    throws_ok(lambda: place_wire((3, 1), (3, 0)), CollisionError, 'conductor without a port')
    throws_ok(lambda: layout.place(xor, 2, 0), CollisionError, 'overlapping elements')
    throws_ok(
        lambda: place_wire((8, 0), (7, 1), (8, 2)), re.compile('touch another'), 'a cell inside beside another element'
    )

with subtest('Two elements joined by their ports'):
    second = xor.oriented('r270')  # its A faces west, towards Y of the first one
    (x1, y1), (x2, y2) = xor.outputs['Y'].at, second.inputs['A'].at
    layout = Layout()
    layout.place(xor)
    layout.place(second, x1 - x2, y1 - y2)
    x, y = second.outputs['Y'].at
    output = (x + x1 - x2, y + y1 - y2)
    grid = Grid(layout.cells)
    grid[xor.inputs['A'].at] = HEAD
    fired = [t for t in range(20) if grid.run(t)[output] == HEAD]
    is_deeply_ok(fired, [8], 'fires once, after both delays')

done_testing()
