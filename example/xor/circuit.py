from wireworld import Circuit, render_entity
from wireworld.library import Xor


def xor_wires():
    circuit = Circuit("XorWires")
    a = circuit.add_input("A", at=(0, 0))
    b = circuit.add_input("B", at=(0, 14))
    xor = circuit.add(Xor, at=(12, 5))
    y = circuit.add_output("Y", at=(30, 7))

    a >> xor.A
    b >> xor.B
    xor.Y >> y
    return circuit


if __name__ == "__main__":
    circuit = xor_wires()
    circuit.input["A"] = True
    print(circuit.element.variants[0].diagram())
    print(render_entity(circuit))
