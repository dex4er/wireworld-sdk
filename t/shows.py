from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import Circuit, Entity
from wirematrix.font import picture
from wirematrix.library import (
    Alarm,
    Bar,
    CharacterDisplay,
    Clock,
    FlipFlopT,
    Lamp,
    Nand,
    Pixel,
    PixelDisplay,
    SevenSegment,
    TickerDisplay,
)
from wirematrix.project import load_circuits
from wirematrix.view import write_shows

EXAMPLES = curfile().dirname().sibling('example')


def rows(*lines: str) -> tuple[tuple[bool, ...], ...]:
    return tuple(tuple(char == '#' for char in line) for line in lines)


with subtest('Lights'):
    for kind in (Lamp(), Lamp(3), Bar(8, wires=2), Pixel()):
        entity = Entity(kind)
        name = entity.element.name
        seen = [entity.shows]
        for on in (True, False):
            entity.input['A'] = on
            entity.logic()
            seen.append(entity.shows)
        is_deeply_ok(seen, [False, True, False], f'{name}: lit by a signal')
    alarm = Entity(Alarm)
    seen = [alarm.shows]
    for on in (True, False):
        alarm.input['A'] = on
        alarm.logic()
        seen.append(alarm.shows)
    is_deeply_ok(seen, [False, True, True], 'Alarm: it stays lit')
    is_deeply_ok([Entity(Lamp).needs, Entity(Alarm).needs], [{'Y': frozenset('A')}] * 2, 'but it is no memory')
    is_ok(Entity(Nand).shows, None, 'nothing to see on a gate')

with subtest('Displays'):
    digits = Entity(SevenSegment)
    is_ok(digits.shows, '0', 'a 0 at the start')
    seen: list[object] = []
    for number in range(16):
        digits.input.update({f'B{weight}': bool(number & weight) for weight in (1, 2, 4, 8)})
        digits.logic()
        seen.append(digits.shows)
    is_deeply_ok(seen, [*'0123456789ABCDEF'], 'the digits')

    pixels = Entity(PixelDisplay)
    is_deeply_ok(pixels.shows, rows(*['...'] * 5), 'nothing at the start')
    pixels.input.update(D0=True, D5=True, D13=True)
    pixels.logic()
    is_deeply_ok(pixels.shows, rows('#..', '..#', '...', '...', '.#.'), 'the pixels in rows')

    letters = Entity(CharacterDisplay('LOT'))
    is_deeply_ok(letters.shows, rows('#..', '#..', '#..', '#..', '###'), 'the first letter at the start')
    letters.input.update(B2=True)
    letters.logic()
    is_deeply_ok(letters.shows, rows('###', '.#.', '.#.', '.#.', '.#.'), 'the third one')
    letters.input.update(B1=True)
    letters.logic()
    is_deeply_ok(letters.shows, picture(' '), 'a number without a letter')

    ticker = Entity(TickerDisplay('AB'))
    for place in range(20):
        ticker.input['A'] = place == 17
        ticker.logic()
    is_deeply_ok(ticker.shows, picture('B'), 'the letter of the moment, until the next one')

with subtest('Simulation'):
    circuit = Circuit('Blinks')
    clock, flip_flop = circuit.add(Clock(120, pace=6)), circuit.add(FlipFlopT)
    lamps = [circuit.add(Lamp) for _ in range(3)]
    clock.Y >> flip_flop.T
    flip_flop.Q >> lamps[0].A
    lamps[0].Y >> lamps[1].A
    lamps[1].Y >> lamps[2].A
    lamps[2].Y >> circuit.add_output('Q')
    circuit.add_label('ON', lamps[0])
    circuit.add_label('ON', circuit.pins['Q'])
    for lamp in lamps[1:]:
        circuit.add_label('SAME', lamp)
    simulation = circuit.simulate()
    is_deeply_ok(simulation.shows, {'ON': False, 'Lamp-2': False, 'Lamp-3': False}, 'labels that only one lamp has')
    seen: list[object] = []
    for _ in range(4):
        simulation.run(110 if not seen else 120)
        seen.append({*simulation.shows.values()})
    is_deeply_ok(seen, [{True}, {False}, {True}, {False}], 'a lamp goes out without signals')

    outer = Circuit('Outer')
    outer.add(circuit).Q >> outer.add_output('Q')
    is_deeply_ok([*outer.simulate().shows], ['Blinks.ON', 'Blinks.Lamp-2', 'Blinks.Lamp-3'], 'in a nested circuit')

with subtest('Examples'):
    simulation = load_circuits(EXAMPLES.child('device', 'ticker', 'circuit.py'))[0].simulate()
    simulation.run(4900)
    is_deeply_ok(
        [*simulation.shows.values()],
        [picture(letter) for letter in 'ELLO W'],
        'the letters on a ticker, from the left to the right',
    )

with subtest('As text'):
    text = write_shows(12, {'SevenSegment': '2', 'Lamp': True, 'SevenSegment-2': 'F', 'Lamp-2': False, 'ON': True})
    is_ok(text, '      12  SevenSegment 2 F, Lamp ● ○, ON ●', 'lights and digits')
    text = write_shows(6, {'PixelDisplay': picture('L'), 'PixelDisplay-2': picture('T')})
    is_deeply_ok(
        text.split('\n')[:3],
        ['       6', '          ██····   ██████', '          ██····   ··██··'],
        'pictures side by side',
    )

done_testing()
