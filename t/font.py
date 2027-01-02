import re

from Pyjo.Test import *

from wirematrix.font import FONT, write

with subtest('Font'):
    is_ok(''.join(FONT), ''.join(map(chr, range(32, 127))), 'characters of ASCII')
    ok(all(len(glyph) == 5 and {len(row) for row in glyph} == {3} for glyph in FONT.values()), 'letters of 3x5')
    shapes = [''.join(glyph) for glyph in FONT.values()]
    same = {tuple(char for char, shape in zip(FONT, shapes, strict=True) if shape == other) for other in shapes}
    is_deeply_ok([chars for chars in same if len(chars) > 1], [('0', 'O')], 'all the others are different')

with subtest('Text'):
    is_ok(str(write('Hi')), '#.#...\n#.#..#\n###...\n#.#..#\n#.#..#', 'letters in a row')
    is_deeply_ok(write('A\nL').bounds(), (0, 0, 2, 10), 'lines')
    is_deeply_ok(write(' L').bounds(), (4, 0, 6, 4), 'a space takes its place')
    throws_ok(lambda: write('caf\xe9'), re.compile("no letters for '\xe9'"), 'unknown letter')

done_testing()
