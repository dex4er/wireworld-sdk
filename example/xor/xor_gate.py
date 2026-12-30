from wireworld import Entity, render_entity
from wireworld.library import Xor


def render() -> None:
    gate = Entity(Xor)
    gate.input['A'] = True
    gate.input['B'] = False
    gate.logic()
    print(f'Y is {gate.output["Y"]}')
    print(render_entity(gate, 'Xor.mc'))


if __name__ == '__main__':
    render()
