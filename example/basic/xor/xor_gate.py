"""The XOR gate alone, without wires: Y is 1 when A and B are different.

It is all there is to it in WireWorld: 5 cells by 7. A signal on A lights the bar at the top, one on B the bar at the
bottom, and the column between them decides. One signal lights two of its cells, and it goes on to Y. Two signals
light three, and a cell with three heads beside it stays dark, so nothing goes on.
"""

from wirematrix import Entity, render_entity
from wirematrix.library import Xor


def render() -> None:
    gate = Entity(Xor)
    gate.input['A'] = True
    gate.input['B'] = False
    gate.logic()
    print(f'Y is {gate.output["Y"]}')
    print(render_entity(gate, 'Xor.rle'))


if __name__ == '__main__':
    render()
