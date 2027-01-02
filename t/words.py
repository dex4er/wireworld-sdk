import re

from Pyjo.Test import *

from wirematrix.words import WordError, Words

with subtest('A number on several wires'):
    words = Words(['CarryIn', 'A0', 'A1', 'A2', 'B2', 'B0', 'B1'], ['S0', 'S1', 'Carry'])
    is_deeply_ok([*words.inputs], ['CarryIn', 'A', 'B'], 'names')
    slots = words.split({'A': 6, 'B': 1, 'CarryIn': True})
    on = [{name for name, signal in slot.items() if signal} for slot in slots]
    is_deeply_ok(on, [{'CarryIn', 'A1', 'A2', 'B0'}], 'one slot, whatever the order of the wires is')
    is_deeply_ok(words.split({}), [dict.fromkeys(['CarryIn', 'A0', 'A1', 'A2', 'B2', 'B0', 'B1'], False)], 'no signals')
    is_deeply_ok(words.split({'A2': 1})[0]['A2'], True, 'a single bit of a number')
    is_deeply_ok(words.join([{'S0': False, 'S1': True, 'Carry': True}]), {'S': 2, 'Carry': 1}, 'an answer')
    is_ok(words.describe(words.inputs), 'CarryIn, A of 3 bits, B of 3 bits', 'description')

with subtest('What is a number'):
    for names, expected in (
        (['B1', 'B2', 'B4', 'B8'], ['B']),
        (['Q0'], ['Q0']),
        (['Q0', 'Q2'], ['Q0', 'Q2']),
        (['Q1', 'Q2', 'Q3'], ['Q1', 'Q2', 'Q3']),
        (['A', 'A0', 'A1'], ['A', 'A0', 'A1']),
        ([], []),
    ):
        is_deeply_ok([*Words(names, []).inputs], expected, ', '.join(names) or 'nothing')
    words = Words(['B1', 'B2', 'B4', 'B8'], [])
    is_deeply_ok([name for name, on in words.split({'B': 10})[0].items() if on], ['B2', 'B8'], 'wires with their worth')

with subtest('A number bit after bit'):
    words = Words(['A', 'B0', 'B1'], ['S'], bits=4)
    slots = words.split({'A': 6, 'B1': 1})
    is_deeply_ok([slot['A'] for slot in slots], [False, True, True, False], 'the lowest bit first')
    is_deeply_ok([slot['B1'] for slot in slots], [True, False, False, False], 'another wire')
    is_deeply_ok(words.join([{'S': bit} for bit in (True, False, False, True)]), {'S': 9}, 'an answer')
    is_ok(words.describe(words.outputs), 'S of 4 bits', 'description')

with subtest('Mistakes'):
    words = Words(['A0', 'A1', 'C'], [])
    wrong: list[tuple[dict[str, object], str]] = [
        ({'A': 4}, 'A is a number from 0 to 3, not 4'),
        ({'A': -1}, 'not -1'),
        ({'A': 1.0}, 'not 1.0'),
        ({'A': '1'}, "not '1'"),
        ({'C': 2}, 'from 0 to 1'),
        ({'X': 1}, 'no input X, there is A, C'),
        ({'A': 1, 'A0': 1}, 'A is given twice'),
    ]
    for values, message in wrong:
        throws_ok(lambda values=values: words.split(values), re.compile(re.escape(message)), message)
    throws_ok(lambda: Words(['A'], [], bits=0), WordError, 'no bits')

done_testing()
