def render():
    from wireworld import Entity, render_entity
    from wireworld.library import Xor

    e = Entity(Xor)
    e.input["A"] = True
    e.input["B"] = False
    e.logic()
    render_entity(e)
