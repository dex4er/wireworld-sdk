"""An RS flip-flop, the simplest memory: it keeps one bit.

A gate has no past. Its output depends only on what is on its inputs now, and when they are gone, so is the result.
But a computer has to remember: a number to add in the next step, the place in the program, a key that was pressed for
a moment. A flip-flop is the circuit for that. It has two states, on and off, and stays in the one that it was put
into for as long as nobody changes it.

It has two inputs, and a short signal on one of them is enough:

    S  R    Q
    -  -    as it was: this is the memory
    1  -    1, S is for "set"
    -  1    0, R is for "reset"
    1  1    0, reset wins

The last row is a matter of design. In the classic flip-flop of two NOR gates, S and R together are forbidden, as
nobody knows in which state it stays afterwards. This one is always off then.

What makes it remember is feedback: the output comes back to the input and keeps itself going. With two NOR gates,
each one holds the other in its state. Here it is a loop of wire with an electron that goes around. S puts the
electron in, R takes it out, and each time it goes around, a signal comes out on Q.

It is useful as it is, to note that something has happened until someone deals with it: an alarm, a request, a carry.
With a few gates before it, it becomes a flip-flop that takes a bit when the clock says so. A row of those is a
register, and many registers are the memory of a computer.

How it is built in WireWorld. This is the one with a loop of 6 cells:

    R # # #
            #
          # # #       the gate of R
            #
          #   # Q     the loop, where the electron goes
          #   #       clockwise
        # # #
      #   #           the entry of S
      #
    S

- The cycle. The electron comes to the same place once in as many generations as the loop has cells. So the flip-flop
  has a rhythm: Q gives a signal every 6 generations, and signals on S and R have to come in that rhythm too. A loop
  of 4 is faster. There is none of 5, as in such a small one some cells would touch and make a shortcut.

- The gate of R. A cell lights up when one or two of its neighbours are heads, but not with three. R lights all three
  cells of the bar just when the electron has to pass below its middle. The next cell of the loop sees too many heads,
  stays dark, and the electron is gone.

- The entry of S. An electron put into a loop would go both ways, and the two would meet and destroy each other. So S
  lights three cells at once, one in the loop and two below it. The cell of the loop behind them sees all three and
  stays dark, and the one ahead sees only one. This leaves one way to go, and it is a diode.

- The timing. S and R have to meet the electron in the same moment, so that R can stop even the one that S has just
  put in. The straight way from S would be one cell too short, so its wire has a bend.

- The output. Q leaves the loop right behind the gate of R. Before the gate, it would give one signal more after each
  reset.

- The faster one, with a loop of 4, has a second loop next to the wire of R. An electron that passes the gate lights
  its bar as well, and a cell needs time before it can light up again. With 6 generations there is enough of it, with
  4 there is not. The second loop lights the bar in each round a moment earlier, so it is always ready for R. This is
  why the faster flip-flop is larger, and never quite still.
"""

import sys

from Pyjo.GetOpt import GetOpt

from wirematrix import Circuit, choose
from wirematrix.library import FlipFlopRS

# What happens to it, from left to right. A "#" is a signal.
#
# 1. It is off, and S sets it. Q goes on by itself, although S is silent again.
# 2. R resets it, and Q is silent.
# 3. S comes twice in a row. The second one changes nothing, as it is on already.
# 4. R resets it again.
# 5. S and R come together: it stays off.
SIGNALS = {
    'S': '..#........##.....#.',
    'R': '.......#.......#..#.',
}


def memory(name: str, period: int, variant: int, signals: dict[str, str]) -> Circuit:
    """A flip-flop, and the signals on their way to it."""
    circuit = Circuit(name, period=period)
    flip_flop = circuit.add(FlipFlopRS, at=(0, 0), variant=variant)
    (_, row_s), (_, row_r), (_, row_q) = (port.at for port in (flip_flop.S, flip_flop.R, flip_flop.Q))

    # The signals wait on long wires: the closest one is the first to come.
    slots = len(signals['S'])
    length = slots * period
    s = circuit.add_input('S', at=(-length, row_s))
    r = circuit.add_input('R', at=(-length, row_r))
    q = circuit.add_output('Q', at=(length // 2, row_q))

    wires = {'S': s >> flip_flop.S, 'R': r >> flip_flop.R}
    flip_flop.Q >> q

    for wire_name, wire in wires.items():
        for slot, char in enumerate(signals[wire_name]):
            if char == '#':
                wire.put((slots - slot) * period)

    for text, place in (('S', s), ('R', r), ('Q', q), ('RS', flip_flop)):
        circuit.add_label(text, place)

    return circuit


def result(circuit: Circuit, slots: int) -> str:
    """What comes out, in the same form as SIGNALS."""
    shape = circuit.element.variants[0]
    assert circuit.period
    first = shape.delay['Q'] - slots * circuit.period
    simulation = circuit.simulate()
    simulation.run(shape.delay['Q'] - 1)
    times = simulation.history['Q']
    return ''.join('#' if first + slot * circuit.period in times else '.' for slot in range(slots))


def flip_flops(signals: dict[str, str]) -> list[Circuit]:
    """The same flip-flop twice: a faster one, with a loop of 4 cells, and a smaller one, with a loop of 6."""
    return [
        memory('FlipFlopFor4', period=4, variant=0, signals=signals),
        memory('FlipFlopFor6', period=6, variant=1, signals=signals),
    ]


circuits = flip_flops(SIGNALS)

if __name__ == '__main__':
    opts = GetOpt().option('s=s', default=SIGNALS['S']).option('r=s', default=SIGNALS['R']).parse()
    if not opts or not opts.s + opts.r or set(opts.s + opts.r) - set('.#'):
        raise SystemExit("Usage: circuit.py [-s '<. and #>'] [-r '<. and #>'] [circuit...]")
    slots = max(len(opts.s), len(opts.r))
    signals = {'S': opts.s.ljust(slots, '.'), 'R': opts.r.ljust(slots, '.')}

    circuits = choose(flip_flops(signals), sys.argv[1:])
    for circuit in circuits:
        print(f'{circuit.name}, a slot has {circuit.period} generations:')
        for name, row in (*signals.items(), ('Q', result(circuit, slots))):
            print(f'  {name} {row}')
