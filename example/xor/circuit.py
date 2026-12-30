from wireworld import Circuit, render_entity
from wireworld.library import Xor

circuit = Circuit("XorWires")

a = circuit.add_input("A")
b = circuit.add_input("B")
xor = circuit.add(Xor, at=(0, 0))
y = circuit.add_output("Y")

a >> xor.A
b >> xor.B
xor.Y >> y

# The state at the start: a signal comes to A.
circuit.input["A"] = True

if __name__ == "__main__":
    simulation = circuit.simulate()
    print(f"Y gets a signal in the generation {simulation.run_until(Y=True)}")
    print(render_entity(circuit, "XorWires.mc"))
