import contextlib
import io
from itertools import product

from Pyjo.File import curfile
from Pyjo.Test import *

from wirematrix import Entity, Period
from wirematrix.golly import find_bgolly
from wirematrix.project import load_module, run_script
from wirematrix.verify import ENGINES, check_entity, verify_circuit

EXAMPLE = curfile().dirname().sibling('example', 'basic', 'full-adder')

engines = {name: engine for name, engine in ENGINES.items() if name != 'bgolly' or find_bgolly()}

module = load_module(EXAMPLE.child('lookahead.py'))
is_deeply_ok([circuit.name for circuit in module.circuits], ['Lookahead', 'Ripple'], 'circuits')

for circuit in module.circuits:
    with subtest(circuit.name):
        is_deeply_ok(circuit.element.variants[0].period, Period(5), 'period')
        wrong: list[tuple[int, int, bool]] = []
        for a, b, carry in product(range(16), range(16), (False, True)):
            circuit.input['CarryIn'] = carry
            for bit in range(4):
                circuit.input[f'A{bit}'] = bool(a >> bit & 1)
                circuit.input[f'B{bit}'] = bool(b >> bit & 1)
            circuit.logic()
            outputs = [circuit.output[name] for name in ('S0', 'S1', 'S2', 'S3', 'Carry')]
            if sum(on << bit for bit, on in enumerate(outputs)) != a + b + carry:
                wrong.append((a, b, carry))
        is_deeply_ok(wrong, [], 'all the sums')
        for name, engine in engines.items():
            verify_circuit(circuit, 5, engine)
            pass_ok(f'cells in {name}')

# In bgolly only, as the ones for signals 4 generations apart are large.
with subtest('Parts'):
    for part in (module.LookAhead, module.PairSums, module.DigitSum):
        if 'bgolly' in engines:
            check_entity(lambda part=part: Entity(part), engine=engines['bgolly'])
            pass_ok(part.__name__)
        else:
            skip('no bgolly', 1)

with subtest('Comparison'):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        run_script(EXAMPLE.child('compare_carry.py'), [])
    text = EXAMPLE.child('README.md').slurp('UTF-8') or ''
    ok(f'```text\n{output.getvalue()}```\n' in text, 'the one in the README is the one of the script')

done_testing()
