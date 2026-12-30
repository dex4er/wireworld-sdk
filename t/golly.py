import random
import re

from Pyjo.File import tempdir
from Pyjo.Test import *

from wireworld import Grid
from wireworld.golly import (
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

with subtest('bgolly runs as the simulator'):
    if not find_bgolly():
        plan(skip_all='bgolly is not installed')
    for seed in range(5):
        grid = random_grid(seed)
        for generations in (0, 1, 7, 50):
            same = bgolly_engine(grid, generations) == grid.run(generations)
            ok(same, f'pattern {seed} after {generations} generations')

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
