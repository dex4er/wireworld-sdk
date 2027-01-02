from itertools import pairwise

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import HEAD, Circuit, Grid
from wirematrix.golly import find_bgolly
from wirematrix.library.composite.seven_segment import LIT, display_for_6
from wirematrix.project import load_circuits, load_module
from wirematrix.verify import ENGINES

EXAMPLE = curfile().dirname().sibling('example', 'device', 'digital-clock', 'circuit.py')
MINUTE = 4032
DAY = 24 * 60
# When the first number has been on the displays for long, just before the last digit changes.
SETTLED = 4900
# How often the bars are looked at while they change, and for how long.
EVERY = 48
CHANGE = 2000

type Cells = set[tuple[int, int]]

# The same for the clock with seconds.
SECOND = 1920
BEFORE = 4880
AT_ONCE = 720

bgolly = find_bgolly()
engine = ENGINES['bgolly' if bgolly else 'wireworld']
module = load_module(EXAMPLE)
seconds = load_module(EXAMPLE.sibling('seconds.py'))
counters = load_module(EXAMPLE.sibling('counters.py'))
signs = {''.join(sorted(bar for bar in LIT if str(number) in LIT[bar])): str(number) for number in range(10)}


def count(counter: Circuit, steps: int) -> tuple[list[int], int]:
    """The numbers that a counter has, one after another, and how many carries have left it."""
    assert counter.loop
    # Later than a signal needs to come back to the gates, and to all the outputs.
    apart = 3 * counter.loop // 6 * 6
    simulation = counter.simulate()
    for step in range(steps):
        simulation.send('T', at=apart * (step + 1))
    simulation.run(apart * (steps + 1))
    numbers: list[int] = []
    for step in range(steps + 1):
        last = range(apart * (step + 1) - 12, apart * (step + 1) - 6)
        numbers.append(
            sum(
                int(name[1:]) * (10 if name[0] == 'A' else 1)
                for name, times in simulation.history.items()
                if name != 'C' and any(time in last for time in times)
            )
        )
    return numbers, len(simulation.history.get('C', []))


def places(circuit: Circuit) -> tuple[list[dict[str, Cells]], list[Cells]]:
    """The cells of each bar of the displays, from the left to the right, and of both dots of the colon."""
    cells = circuit.element.variants[0].cells
    # There are no pins to compare, and the wires may go beyond the elements.
    everything = [(part.at[0] + x, part.at[1] + y) for part in circuit.parts for x, y in part.variant.cells]
    left, top = next(
        (left, top)
        for left in range(50)
        for top in range(300)
        if all((left + x, top + y) in cells for x, y in everything)
    )
    inside = display_for_6()
    first = inside.pins['B1'].at
    # The order in which the display adds them.
    bars = [part for part in inside.parts if part.name.startswith('Bar')]
    displays: list[dict[str, Cells]] = []
    for display in (part for part in circuit.parts if part.name.startswith('SevenSegment')):
        x0, y0 = left + display.B1.at[0] - first[0], top + display.B1.at[1] - first[1]
        displays.append(
            {
                letter: {(x0 + bar.at[0] + x, y0 + bar.at[1] + y) for x, y in bar.variant.cells}
                for letter, bar in zip('FGEDABC', bars, strict=True)
            }
        )
    colon = [
        {(left + part.at[0] + x, top + part.at[1] + y) for x, y in part.variant.cells}
        for part in circuit.parts
        if part.name.startswith('Pixel')
    ]
    return displays, colon


def lit(grid: Grid, displays: list[dict[str, Cells]]) -> list[str]:
    """The bars of each display with electrons. A bar is long, so there is always one somewhere."""
    heads = {point for point, state in grid.items() if state == HEAD}
    return [''.join(sorted(letter for letter, place in display.items() if heads & place)) for display in displays]


def digits(shown: list[str]) -> str:
    return ''.join(signs.get(bars, '?') for bars in shown)


def after(hour: int, minute: int, minutes: int) -> str:
    time = (hour * 60 + minute + minutes) % DAY
    return f'{time // 60:02}{time % 60:02}'


with subtest('Counters'):
    # A carry leaves at the end of each round.
    is_deeply_ok(count(counters.units(0), 12), ([*range(10), 0, 1, 2], 1), 'from 0 to 9')
    is_deeply_ok(count(counters.tens(0), 8), ([*range(6), 0, 1, 2], 1), 'from 0 to 5')
    is_deeply_ok(count(counters.hours(0), 26), ([*range(24), 0, 1, 2], 0), 'from 0 to 23')
    for name, end in (('units', 10), ('tens', 6), ('hours', 24)):
        found = [count(getattr(counters, name)(start), 1)[0] for start in range(end)]
        is_deeply_ok(found, [[start, (start + 1) % end] for start in range(end)], f'{name}: each number at the start')

with subtest('example/device/digital-clock/circuit.py'):
    circuits = load_circuits(EXAMPLE)
    is_deeply_ok([circuit.name for circuit in circuits], ['DigitalClock'], 'circuits')
    if not bgolly:
        skip('no bgolly', 4)
    else:
        circuit = circuits[0]
        displays, colon = places(circuit)
        grid = start = engine(circuit.element.variants[0].cells, SETTLED)
        seen = [digits(lit(grid, displays))]
        # Each hour once, and each time another minute.
        for _ in range(25):
            grid = engine(grid, 61 * MINUTE)
            seen.append(digits(lit(grid, displays)))
        is_deeply_ok(seen, [after(21, 37, 61 * step) for step in range(26)], 'the time, each 61 minutes')
        # A JK flip-flop may keep the same state in two ways, so one day is not enough.
        is_ok(engine(start, 2 * DAY * MINUTE), start, 'after two days it begins anew')
        halves = [engine(start, half * MINUTE // 2 - 300) for half in range(1, 5)]
        glowing = [[sum(half.get(point) == HEAD for point in dot) > 20 for dot in colon] for half in halves]
        is_deeply_ok(glowing, [[True] * 2, [False] * 2] * 2, 'the colon is lit in the first half of each minute')

# In these many bits change at once, and a display that looks just then finds another number.
for hour, minute in ((23, 59), (19, 59), (5, 37), (3, 39)):
    with subtest(f'{hour}:{minute}'):
        circuit = module.digital_clock('Watched', hour, minute)
        displays = places(circuit)[0]
        grid = engine(circuit.element.variants[0].cells, SETTLED)
        seen = [lit(grid, displays)]
        for _ in range(CHANGE // EVERY):
            grid = engine(grid, EVERY)
            seen.append(lit(grid, displays))
        is_deeply_ok(
            [digits(seen[0]), digits(seen[-1])], [after(hour, minute, 0), after(hour, minute, 1)], 'the next minute'
        )
        for place, name in enumerate(('tens of hours', 'hours', 'tens of minutes', 'minutes')):
            # A wrong digit between two right ones would change more bars than there is need for.
            changed = sum(len(set(one[place]) ^ set(two[place])) for one, two in pairwise(seen))
            is_ok(changed, len(set(seen[0][place]) ^ set(seen[-1][place])), f'{name}: no bar changes in vain')


def later(time: str, more: int) -> str:
    hour, minute, second = (int(time[place : place + 2]) for place in (0, 2, 4))
    total = (hour * 3600 + minute * 60 + second + more) % (60 * DAY)
    return f'{total // 3600:02}{total // 60 % 60:02}{total % 60:02}'


with subtest('example/device/digital-clock/seconds.py'):
    circuits = load_circuits(EXAMPLE.sibling('seconds.py'))
    is_deeply_ok([circuit.name for circuit in circuits], ['SecondsClock'], 'circuits')
    if not bgolly:
        skip('no bgolly', 3)
    else:
        circuit = circuits[0]
        displays, colon = places(circuit)
        grid = start = engine(circuit.element.variants[0].cells, BEFORE)
        seen = [digits(lit(grid, displays))]
        # Each hour once, and each time another minute and another second.
        for _ in range(25):
            grid = engine(grid, 3661 * SECOND)
            seen.append(digits(lit(grid, displays)))
        is_deeply_ok(seen, [later('213700', 3661 * step) for step in range(26)], 'the time, each 3661 seconds')
        is_ok(engine(start, 120 * DAY * SECOND), start, 'after two days it begins anew')
        # From the moment when the digits change, in the middle of both halves.
        halves = [engine(start, 750 + half * SECOND // 2) for half in range(4)]
        glowing = [[sum(half.get(point) == HEAD for point in dot) > 20 for dot in colon] for half in halves]
        is_deeply_ok(glowing, [[True] * 4, [False] * 4] * 2, 'the colons are lit in the first half of each second')

for time in ('235959', '195959', '053737', '033939'):
    with subtest(f'{time} with seconds'):
        circuit = seconds.seconds_clock('Watched', *(int(time[place : place + 2]) for place in (0, 2, 4)))
        displays = places(circuit)[0]
        grid = engine(circuit.element.variants[0].cells, BEFORE)
        seen = [lit(grid, displays)]
        for _ in range(AT_ONCE // EVERY):
            grid = engine(grid, EVERY)
            seen.append(lit(grid, displays))
        is_deeply_ok([digits(seen[0]), digits(seen[-1])], [time, later(time, 1)], 'all the digits change at once')
        for place in range(6):
            changed = sum(len(set(one[place]) ^ set(two[place])) for one, two in pairwise(seen))
            is_ok(
                changed, len(set(seen[0][place]) ^ set(seen[-1][place])), f'digit {place + 1}: no bar changes in vain'
            )

with subtest('What is typed'):
    is_deeply_ok([module.read(text) for text in ('0:00', '07:05', '23:59')], [(0, 0), (7, 5), (23, 59)], 'times')
    for text in ('', '12', '24:00', '12:60', '1:2', '-1:00', '7:05:09'):
        is_ok(module.read(text), None, f'not "{text}"')
    is_deeply_ok(module.read('7:05:09', seconds=True), (7, 5, 9), 'with seconds')
    for text in ('7:05', '24:00:00', '0:60:00', '0:00:60'):
        is_ok(module.read(text, seconds=True), None, f'not "{text}" with seconds')

done_testing()
