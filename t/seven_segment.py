import re

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import CONDUCTOR, HEAD, TAIL, Circuit, Entity, Grid
from wirematrix.golly import find_bgolly
from wirematrix.library import Bar, SevenSegment, SevenSegmentDecoder
from wirematrix.library.composite.rom import late_for_4, late_for_6
from wirematrix.library.composite.seven_segment import display_for_4, display_for_6
from wirematrix.project import load_circuits
from wirematrix.verify import ENGINES, check_entity

EXAMPLE = curfile().dirname().sibling('example', 'device', 'seven-segment')
TICK = 768
# The bars in the order of the drawings below, from the top to the bottom.
SIGNS = """
 _     _  _     _  _  _  _  _  _     _     _  _
| |  | _| _||_||_ |_   ||_||_||_||_ |   _||_ |_
|_|  ||_  _|  | _||_|  ||_| _|| ||_||_ |_||_ |
"""

type Cells = set[tuple[int, int]]

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}
# For what takes long.
fastest = engines.get('bgolly', ENGINES['wireworld'])


def wanted(number: int) -> str:
    """The bars of a number, from the drawings."""
    rows = [f'{row:<48}'[3 * number : 3 * number + 3] for row in SIGNS.split('\n')[1:4]]
    seen = {
        'A': rows[0][1],
        'F': rows[1][0],
        'G': rows[1][1],
        'B': rows[1][2],
        'E': rows[2][0],
        'D': rows[2][1],
        'C': rows[2][2],
    }
    return ''.join(sorted(letter for letter, sign in seen.items() if sign != ' '))


def bars(display: Circuit) -> dict[str, Cells]:
    """The cells of each bar in the shape of a display, by the place of the bar."""
    pin, port = display.pins['B1'].at, display.element.variants[0].inputs['B1'].at
    left, top = port[0] - pin[0], port[1] - pin[1]
    parts = [part for part in display.parts if part.name.startswith('Bar')]
    # From the top to the bottom, and from the left to the right.
    parts.sort(key=lambda part: (part.at[1], part.at[0]))
    return {
        letter: {(left + part.at[0] + x, top + part.at[1] + y) for x, y in part.variant.cells}
        for letter, part in zip('AFBGECD', parts, strict=True)
    }


def lit(grid: Grid, places: dict[str, Cells], generations: int) -> str:
    """The bars with electrons in one of the next generations."""
    seen: set[str] = set()
    for _ in range(generations):
        heads = {point for point, state in grid.items() if state == HEAD}
        seen |= {letter for letter, place in places.items() if heads & place}
        grid = grid.run(1)
    return ''.join(sorted(seen))


with subtest('SevenSegment'):
    for variant, (period, display) in enumerate(((4, display_for_4()), (6, display_for_6()))):
        shape = Entity(SevenSegment).element.variants[variant]
        places = bars(display)
        is_ok(sum(len(place) for place in places.values()), 7 * 242, f'seven bars, period {period}')
        is_ok(lit(shape.cells, places, period), wanted(0), 'it shows a 0 at the start')
        time = 1200
        for name, engine in engines.items():
            seen: list[str] = []
            # Its pattern is large to write. In these four each bit and each bar is on and off.
            numbers = [1, 2, 4, 12] if name == 'bgolly' else list(range(16))
            for number in numbers:
                grid = Grid(shape.cells)
                for bit in range(4):
                    x, y = shape.inputs[f'B{2**bit}'].at
                    grid.update({(x, y - step): CONDUCTOR for step in range(1, time + 2)})
                    if number >> bit & 1:
                        for step in range(0, time, period):
                            grid[x, y - step], grid[x, y - step - 1] = HEAD, TAIL
                # The last signals are still on their way through the wires.
                seen.append(lit(engine(grid, time - 6), places, period))
            is_deeply_ok(seen, [wanted(number) for number in numbers], f'the digits in {name}, period {period}')

with subtest('A number that changes'):

    def digits(before: int, after: int, moment: int) -> list[int]:
        """What the decoder finds after the change, so many periods after the start of a round."""
        decoder = SevenSegmentDecoder()
        shown: list[int] = []
        for number, slots in ((before, 32 + moment), (after, 48)):
            decoder.B1, decoder.B2, decoder.B4, decoder.B8 = (bool(number >> bit & 1) for bit in range(4))
            for _ in range(slots):
                decoder.logic()
                shown.append(decoder.search.found)
        return shown[-48:]

    wrong = {
        moment
        for moment in range(16)
        for before in range(16)
        for after in range(16)
        if set(digits(before, after, moment)) - {before, after}
    }
    is_deeply_ok(sorted(wrong), list(range(1, 8)), 'a wrong digit is possible only in the first half of a round')
    last = {digits(before, after, moment)[-1] == after for moment in wrong for before in (3, 7) for after in (4, 8)}
    is_deeply_ok(last, {True}, 'and the right one follows it')

with subtest('Stage'):
    for period, make in ((4, late_for_4), (6, late_for_6)):
        for weight in (1, 2, 4, 8):
            check_entity(lambda make=make, weight=weight: make(weight), engine=fastest)
            pass_ok(f'the cells for {weight}, period {period}')
            # The pulse alone, and then with the bit.
            times: list[int] = []
            for names in (['P'], ['P', 'B']):
                simulation = make(weight).simulate()
                simulation.send(*names, at=0)
                simulation.run(200)
                times += simulation.history['Y']
            is_ok(times[1] - times[0], weight * period, f'the pulse waits for {weight} periods')

with subtest('Bar'):
    for length, wires in ((40, 2), (40, 4), (40, 8), (40, 16), (16, 8)):
        shape = Entity(Bar(length, wires)).element.variants[0]
        is_ok(sum(x == length // 2 for x, _ in shape.cells), wires, f'{wires} wires side by side')
        x, y = shape.inputs['A'].at
        grid = Grid(shape.cells)
        grid[x, y] = HEAD
        electrons = [sum(state == HEAD for state in grid.run(time).values()) for time in range(length + 1)]
        is_ok(max(electrons), wires, 'an electron in each of them')
        is_ok((electrons[-2], electrons[-1]), (1, 0), 'they meet at the other end and are gone')
    throws_ok(lambda: Bar(40, 6), re.compile('2, 4, 8 or more, not 6'), 'a wrong number of wires')
    throws_ok(lambda: Bar(15, 8), re.compile('at least 16 cells'), 'too short')

for script, title, inside, distance in (
    ('circuit.py', 'SevenSegment', display_for_6(), 3),
    ('period4.py', 'SevenSegmentFor4', display_for_4(), 4),
):
    with subtest(f'example/device/seven-segment/{script}'):
        circuits = load_circuits(EXAMPLE.child(script))
        is_deeply_ok([circuit.name for circuit in circuits], [title], 'circuits')
        circuit = circuits[0]
        start = circuit.element.variants[0].cells
        for name, engine in engines.items():
            # There is no output to compare, so the cells of both engines are.
            is_ok(engine(start, 16 * TICK), start.run(16 * TICK), f'the same cells in {name}')

        # Where the display is in the circuit, whose wires may go beyond the elements.
        display = next(part for part in circuit.parts if part.name == 'SevenSegment')
        everything = [(part.at[0] + x, part.at[1] + y) for part in circuit.parts for x, y in part.variant.cells]
        left, top = next(
            (left, top)
            for left in range(100)
            for top in range(100)
            if all((left + x, top + y) in start for x, y in everything)
        )
        x, y = display.at
        places = {
            letter: {(left + x + column, top + y + row) for column, row in place}
            for letter, place in bars(inside).items()
        }

        # The bars, a tick after another. The display needs a while, so the change is in the middle of each part.
        every = 48
        grid = start.run(2 * TICK + TICK // 2)
        seen = []
        for _ in range(17 * TICK // every):
            seen.append(lit(grid, places, distance))
            grid = grid.run(every)
        found: list[int] = []
        longest = 0
        known = [wanted(number) for number in range(16)]
        for tick in range(17):
            during = seen[tick * TICK // every : (tick + 1) * TICK // every]
            changes = [
                [
                    moment
                    for moment, (one, two) in enumerate(zip(during, during[1:], strict=False))
                    if (bar in one) != (bar in two)
                ]
                for bar in 'ABCDEFG'
            ]
            ok(all(len(moments) <= 1 for moments in changes), f'tick {tick}: no bar changes twice')
            moments = [moment for some in changes for moment in some]
            longest = max(longest, (max(moments) - min(moments) + 1) * every)
            found.append(known.index(during[-1]))
        diag(f'first digit {found[0]}, a change takes up to {longest} generations')
        is_deeply_ok(
            [(number - found[0]) % 16 for number in found], [tick % 16 for tick in range(17)], 'one digit after another'
        )
        ok(longest < TICK // 2, 'and each one stands still for most of the time')
        settled = start.run(2 * TICK)
        is_ok(settled.run(16 * TICK), settled, 'and then it begins anew')

        # Golly skips generations when it runs faster, mostly powers of 8. All of them are multiples of 4, and none is one of 3 or 6.
        screen = set[tuple[int, int]]().union(*places.values())
        # The last digit has been complete for a while then.
        still = start.run(4 * TICK + TICK // 2)
        changed = [any(still[point] != later[point] for point in screen) for later in (still.run(8), still.run(64))]
        is_deeply_ok(changed, [distance == 3] * 2, 'whether the light moves in every 8th and 64th generation')

done_testing()
