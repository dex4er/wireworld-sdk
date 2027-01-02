"""The face of a digital clock: the digits and the colons, and the places of the counters above them."""

from counters import BITS

from wirematrix import Circuit, Endpoint
from wirematrix.circuit import Part
from wirematrix.library import Delay, Doubler, Pixel, SevenSegment


def above(place: int, counter: Circuit, output: str) -> tuple[int, int]:
    """Where a counter has this output right above the first input of the display at this place."""
    x, y = counter.element.variants[0].outputs[output].at
    return place + BITS[1] - x, -y


def digit(counter: Part, name: str, weights: tuple[int, ...]) -> dict[int, Endpoint]:
    """The bits of a digit that a counter has under such a name."""
    return {weight: counter.ports[f'{name}{weight}'] for weight in weights}


def add_digit(circuit: Circuit, at: tuple[int, int], bits: dict[int, Endpoint]) -> None:
    """A display. The bits that a digit never has are always 0."""
    display = circuit.add(SevenSegment, at=at)
    for weight, bit in bits.items():
        bit >> display.ports[f'B{weight}']
    for weight in BITS.keys() - bits.keys():
        circuit.ground(display.ports[f'B{weight}'])


def add_colon(circuit: Circuit, at: tuple[int, int], light: Endpoint) -> None:
    """Two dots. They get twice as many signals as there are in the wire, as the bars of the digits do, so they are as bright."""
    x, y = at
    brighter = circuit.add(Doubler, at=(x, y), orientation='r90')
    dots = [circuit.add(Pixel(4), at=(x + 8, y + below)) for below in (25, 75)]
    light >> brighter.A
    for dot in dots:
        brighter.Y >> dot.A


def later(circuit: Circuit, signal: Endpoint, generations: int, at: tuple[int, int]) -> Endpoint:
    """A signal that comes from above, after such a time. Several delays below each other are as narrow as the wires need."""
    x, y = at
    while generations:
        part = min(generations, 576)
        delay = circuit.add(Delay(part), at=(x - 1, y), orientation='r90')
        signal >> delay.A
        signal = delay.Y
        y += delay.variant.height + 1
        generations -= part
    return signal
