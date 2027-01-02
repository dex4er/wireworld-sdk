"""What the circuits of nand.py, nor.py and mixed.py share.

A gate is a function here: it takes signals and returns a signal. So a circuit reads as a formula:
not_(nand(a, b)) is a NAND gate with an inverter behind it.
"""

from collections.abc import Callable
from itertools import product

from wirematrix import Circuit, Endpoint
from wirematrix.library import Alarm, Nand, Nor


def nand(a: Endpoint, b: Endpoint) -> Endpoint:
    gate = a.circuit.add(Nand)
    a >> gate.A
    b >> gate.B

    a.circuit.add_label('NAND', gate)
    return gate.Y


def nor(a: Endpoint, b: Endpoint) -> Endpoint:
    gate = a.circuit.add(Nor)
    a >> gate.A
    b >> gate.B

    a.circuit.add_label('NOR', gate)
    return gate.Y


def alarm(signal: Endpoint) -> Endpoint:
    """The same signal behind a ring, which stays lit when it was 1."""
    ring = signal.circuit.add(Alarm)
    signal >> ring.A
    return ring.Y


def build(name: str, function: Callable[..., Endpoint], inputs: str = 'AB') -> Circuit:
    """A circuit of a function that takes the signals of the inputs and returns the one of the output."""
    circuit = Circuit(name)
    pins = [circuit.add_input(pin) for pin in inputs]
    output = circuit.add_output('Y')
    # There is an alarm on each input, but none on the output. NAND and NOR give 1 for no signals at all, and they do so
    # again and again, also before the answer comes, so one there would always be lit.
    function(*map(alarm, pins)) >> output

    for pin in (*pins, output):
        circuit.add_label(pin.name, pin)
    return circuit


def show(*circuits: Circuit) -> None:
    """Print the tables of truth, taken from the simulation."""
    for circuit in circuits:
        delay = circuit.element.variants[0].delay['Y']
        rows: list[str] = []
        for values in product((False, True), repeat=len(circuit.input)):
            circuit.input.update(zip(circuit.input, values, strict=True))
            result = circuit.simulate().run(delay)['Y']
            rows.append(f'{"".join(str(int(value)) for value in values)} -> {int(result)}')
        gates = len(circuit.parts) - len(circuit.input)
        print(f'{circuit.name:8} gates: {gates}   {",  ".join(rows)}')
