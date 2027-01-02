import os
import random
import re
from unittest import mock

from Pyjo.File import tempdir
from Pyjo.Test import *

from wirematrix import HEAD, Grid
from wirematrix.colours import Colours
from wirematrix.golly import (
    GollyError,
    Session,
    bgolly,
    bgolly_engine,
    find_bgolly,
    from_rle,
    read_pattern,
    to_rle,
    write_pattern,
)


def random_grid(seed: int) -> Grid:
    rng = random.Random(seed)
    points = [(rng.randrange(-20, 30), rng.randrange(-9, 40)) for _ in range(400)]
    return Grid({point: rng.randint(1, 3) for point in points})


with subtest('RLE'):
    grid = random_grid(1).normalized()
    ok(from_rle(to_rle(grid, ['a comment'])) == grid, 'round trip')
    other = 'x = 3, y = 1, rule = Other\nADA!'
    throws_ok(lambda: from_rle(other), re.compile('not a WireWorld pattern'), 'other rule')
    coloured = to_rle(grid, ['a comment'], Colours(tail=(1, 2, 3)))
    ok(from_rle(coloured) == grid, 'with colours')
    like_ok(
        coloured,
        r'!\n\n@RULE WireWorld\n(.*\n)+@COLORS\n0 48 48 48\n1 255 244 160\n2 1 2 3\n3 122 70 22\n$',
        'after it',
    )

with subtest('The rule in a file'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    for seed in range(5):
        grid = random_grid(seed)
        with tempdir() as directory:
            source, target = directory.child('before.rle'), directory.child('after.rle')
            write_pattern(source, grid, colours=Colours())
            bgolly(source, target, 9)
            ok(read_pattern(target) == grid.run(9).normalized(), f'pattern {seed} runs as in the one of Golly')

with subtest('bgolly runs as the simulator'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    for seed in range(5):
        grid = random_grid(seed)
        for generations in (0, 1, 7, 50):
            same = bgolly_engine(grid, generations) == grid.run(generations)
            ok(same, f'pattern {seed} after {generations} generations')

with subtest('A bgolly that goes on'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    grid = random_grid(3)
    session = Session(grid)
    points = [*grid]
    is_deeply_ok(session.run(0, [], points[:50]), [grid[point] for point in points[:50]], 'cells where they were')
    for generations, heads in ((1, points[:9]), (7, []), (0, points[9:12]), (50, points[20:30])):
        grid = grid.run(generations)
        grid.update(dict.fromkeys(heads, HEAD))
        same = session.run(generations, heads, points) == [grid[point] for point in points]
        ok(same, f'{generations} generations more and {len(heads)} new heads')
    many = points * (30_000 // len(points))
    ok(session.run(0, [], many) == [grid[point] for point in many], 'more questions than a pipe has room for')
    session.close()
    throws_ok(lambda: session.run(1, [], []), ValueError, 'it takes nothing after it is closed')

with subtest('A program that is not bgolly'), tempdir() as directory:
    program = directory.child('bgolly').spew('#!/bin/sh\necho no such option\n', 'UTF-8')
    program.chmod(0o755)
    with mock.patch.dict(os.environ, BGOLLY=str(program)):
        throws_ok(lambda: Session(random_grid(1)), re.compile('bgolly has stopped: no such option'), 'its message')
        throws_ok(lambda: Session(random_grid(1)), GollyError, 'and the class of the error')

with subtest('Macrocell through bgolly'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    with tempdir() as directory:
        path = directory.child('x.mc')
        grid = random_grid(1).normalized()
        write_pattern(path, grid)
        like_ok(path.slurp('UTF-8'), r'^\[M2\]', 'header')
        ok(read_pattern(path) == grid, 'round trip')

done_testing()
