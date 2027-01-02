"""Circuits as Verilog: a chip whose parts are the cells of WireWorld, each one with two flip-flops for its state."""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Iterable

from .element import Variant
from .grid import CONDUCTOR, HEAD, TAIL, Point
from .wire import around

# What a port cannot be called: the other names in the module, and the words of the language that are likely ones.
TAKEN = frozenset(
    """
    clk reset tick age light head always and assign begin buf bufif0 bufif1 case cell cmos config deassign default defparam design disable edge else end
    endcase endmodule event for force forever fork function generate genvar if include initial inout input instance integer join large
    liblist library localparam medium module nand negedge nmos nor not or output parameter pmos posedge primitive pull0 pull1 real
    realtime reg release repeat scalared signed small specify specparam strong0 strong1 supply0 supply1 table task time tri unsigned use
    vectored wait wand weak0 weak1 while wire wor xnor xor
    """.split()
)

# What labels have in them and would only be a line in a name.
SIGNS = {'<': 'lt', '=': 'eq', '>': 'gt', '+': 'plus'}

CELL = """
// A cell that is not empty. Without electrons it is a conductor, and the head of one comes to it from one or two neighbours.
module {name}_cell #(parameter NEAR = 1, parameter HEAD = 0, parameter TAIL = 0) (
    input  wire clk,
    input  wire reset,
    input  wire signal,
    input  wire [NEAR-1:0] near,
    output wire head
);
    reg hot, tail;
    reg [3:0] count;
    integer i;

    // A signal from the outside is a head as well.
    assign head = hot | signal;

    always @* begin
        count = 4'd0;
        for (i = 0; i < NEAR; i = i + 1)
            count = count + {{3'd0, near[i]}};
    end

    always @(posedge clk)
        if (reset) begin
            hot  <= HEAD;
            tail <= TAIL;
        end else begin
            hot  <= ~head & ~tail & (count == 4'd1 | count == 4'd2);
            tail <= head;
        end
endmodule
"""

LAMP = """
// A light that is on as long as signals come, so many generations apart.
module {name}_lamp #(parameter APART = 6) (
    input  wire clk,
    input  wire reset,
    input  wire head,
    output wire on
);
    reg [$clog2(APART + 1)-1:0] left;

    assign on = left != 0;

    always @(posedge clk)
        if (reset)
            left <= 0;
        else if (head)
            left <= APART;
        else if (on)
            left <= left - 1'b1;
endmodule
"""

ALARM = """
// A light that stays on after the first signal.
module {name}_alarm (
    input  wire clk,
    input  wire reset,
    input  wire head,
    output reg  on
);
    always @(posedge clk)
        on <= ~reset & (on | head);
endmodule
"""


def identifier(text: str, taken: Collection[str] = TAKEN) -> str:
    """A name for Verilog, and another one when it is taken."""
    for sign, word in SIGNS.items():
        text = text.replace(sign, f'_{word}_')
    name = re.sub(r'\W', '_', text, flags=re.ASCII)
    if not re.match(r'[A-Za-z_]', name):
        name = f'_{name}'
    while name in taken:
        name += '_'
    return name


def naming(taken: Collection[str] = TAKEN) -> Callable[[str], str]:
    """A function that gives names for Verilog, each one only once."""
    known = {*TAKEN, *taken}

    def named(text: str) -> str:
        found = identifier(text, known)
        known.add(found)
        return found

    return named


def in_order(names: Iterable[str]) -> list[str]:
    """As people count: D2 is before D10."""
    return sorted(names, key=lambda name: re.sub(r'\d+', lambda digits: digits[0].zfill(9), name))


def no_signs(name: str) -> str:
    return f'{name} has neither an output nor a light, so nobody could see what such a chip does'


def needed(shape: Variant) -> list[Point]:
    """The cells that do something, in the order in which we read.

    What only shines is left out, and so is all that no signal can come to, as labels.
    """
    shining = {point for light in shape.lights.values() for point in light.cells}
    waiting = [port.at for port in shape.ports.values()]
    waiting += [light.at for light in shape.lights.values()]
    waiting += [point for point, state in shape.cells.items() if state != CONDUCTOR]
    found: set[Point] = set()
    while waiting:
        point = waiting.pop()
        if point in found or point in shining or point not in shape.cells:
            continue
        found.add(point)
        waiting += around(point)
    return sorted(found, key=lambda point: (point[1], point[0]))


def to_verilog(name: str, shape: Variant) -> str:
    """A module with the ports of the shape, and with an output for each of its lights."""
    if not shape.outputs and not shape.lights:
        raise ValueError(no_signs(name))
    module = identifier(name)
    named = naming()
    inputs = {port.at: named(port.name) for port in shape.inputs.values()}
    outputs = {port.name: named(port.name) for port in shape.outputs.values()}
    order = in_order(shape.lights)
    lights = {key: named(f'light_{key}') if key else 'light' for key in order}

    cells = needed(shape)
    # A wire for each one, as simulators are slow with a single wide vector: each change in it wakes up all the cells.
    heads = {point: named(f'x{point[0]}_y{point[1]}') for point in cells}
    least = shape.period.least if shape.period else 1
    ports = [
        *(f'input  wire {port}' for port in ('clk', 'reset', *inputs.values())),
        *(f'output wire {port}' for port in (*outputs.values(), *lights.values())),
    ]
    about = [
        f'{name} as a chip, with {len(cells)} cells of WireWorld. It is made by wirematrix export.',
        '',
        'Each tick of clk is a generation. After a tick with reset the cells are as at the start, and this is the generation 0.',
    ]
    if inputs:
        rhythm = f'at multiples of {least} generations' if shape.clocked else f'{least} generations or more apart'
        about.append(f'A signal is a 1 for a single tick. Signals come {rhythm}.')
    about += [f'{outputs[port]} gives its signal {delay} generations later.' for port, delay in shape.delay.items()]

    body: list[str] = []
    for point, head in heads.items():
        near = ', '.join(heads[other] for other in around(point) if other in heads)
        start = {HEAD: ', .HEAD(1)', TAIL: ', .TAIL(1)'}.get(shape.cells[point], '')
        body.append(
            f'{module}_cell #(.NEAR({near.count(",") + 1}){start}) {named(f"cell_{head}")} '
            f'(clk, reset, {inputs.get(point, "1'b0")}, {{{near or "1'b0"}}}, {head});'
        )
    for key in order:
        light, on = shape.lights[key], lights[key]
        kind = f'{module}_alarm' if light.keeps else f'{module}_lamp #(.APART({light.apart or least}))'
        body.append(f'{kind} {named(f"{on}_on")} (clk, reset, {heads[light.at]}, {on});')
    body += [f'assign {outputs[port.name]} = {heads[port.at]};' for port in shape.outputs.values()]

    parts = [CELL]
    parts += [LAMP] if any(not light.keeps for light in shape.lights.values()) else []
    parts += [ALARM] if any(light.keeps for light in shape.lights.values()) else []
    return '\n'.join(
        [
            *(f'// {line}'.rstrip() for line in about),
            '',
            f'module {module} (',
            ',\n'.join(f'    {port}' for port in ports),
            ');',
            *(f'    wire {head};' for head in heads.values()),
            '',
            *(f'    {line}' for line in body),
            'endmodule',
            *(part.format(name=module).rstrip('\n') for part in parts),
            '',
        ]
    )
