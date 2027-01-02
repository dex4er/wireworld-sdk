"""Files made of elements and circuits: patterns for Golly, pictures and diagrams."""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from Pyjo.File import File, path

from .circuit import Circuit
from .colours import Colours
from .element import Variant
from .entity import Entity
from .golly import HOME, write_pattern
from .grid import CONDUCTOR, HEAD, TAIL, Grid
from .image import to_gif, to_png
from .mermaid import to_mermaid
from .stream import alone
from .svg import to_svg
from .verilog import to_verilog
from .verilog_model import to_verilog_model

# The formats with the suffixes of their files.
FORMATS = {
    'rle': 'rle',
    'mc': 'mc',
    'png': 'png',
    'gif': 'gif',
    'text': 'txt',
    'mermaid': 'mmd',
    'svg': 'svg',
    'verilog-wireworld': 'wireworld.v',
    'verilog-model': 'model.v',
}


# The least generations of an animation, enough to see a clock work.
SHORTEST = 24


def draw(shape: Variant, signals: Iterable[str] = (), leads: int = 0) -> Grid:
    """The cells of a shape with leads cells of wire on each port, and signals on inputs.

    The heads start on the ports, so an output fires in the generation of its delay.
    """
    grid = Grid(shape.cells)
    for port in shape.ports.values():
        for i in range(1, leads + 1):
            grid[port.at[0] + i * port.facing[0], port.at[1] + i * port.facing[1]] = CONDUCTOR
    for name in signals:
        port = shape.inputs[name]
        grid[port.at] = HEAD
        # Nothing is behind the head without a lead, so it needs no tail to go forward.
        if leads:
            grid[port.at[0] + port.facing[0], port.at[1] + port.facing[1]] = TAIL
    return grid


def frames(grid: Grid, generations: int, step: int) -> Iterator[Grid]:
    """The states from the first one on, each a step of generations later."""
    yield grid
    for _ in range(step, generations + 1, step):
        grid = grid.run(step)
        yield grid


def write_shape(
    target: str | File,
    name: str,
    shape: Variant,
    signals: Iterable[str] = (),
    leads: int = 0,
    generations: int = 0,
    until: int | None = None,
    step: int = 1,
    scale: int | None = None,
    colors: str = '',
    source: str = '',
) -> File:
    target = path(target)
    if colors and target.extname not in ('gif', 'png', 'rle'):
        raise ValueError('only a picture, .gif or .png, and .rle have colors')
    if target.extname != 'gif' and (until is not None or step != 1):
        raise ValueError('only an animation, .gif, has more generations than one')
    if target.extname not in ('gif', 'png') and scale is not None:
        raise ValueError('only a picture, .gif or .png, has a scale')
    if step < 1 or (scale is not None and scale < 1):
        raise ValueError('the step and the scale are at least 1')
    if target.extname == 'txt':
        if generations:
            raise ValueError('a diagram has the state of the start only, without generations')
        return target.spew(shape.diagram() + '\n', 'UTF-8')
    if target.extname == 'v':
        if not str(target).endswith('.wireworld.v'):
            raise ValueError(f'{target}: a file of Verilog ends with .wireworld.v or with .model.v')
        if generations:
            raise ValueError('a chip begins with the state of the start, without generations')
        return target.spew(to_verilog(name, shape), 'UTF-8')
    grid = draw(shape, signals, leads).run(generations)
    if target.extname == 'png':
        return target.spew(to_png(grid, scale or 12, Colours.chosen(colors)))
    if target.extname == 'gif':
        if until is None:
            until = generations + max(SHORTEST, *shape.delay.values())
        if until < generations:
            raise ValueError(f'an animation from the generation {generations} cannot end in {until}')
        pictures = frames(grid, until - generations, step)
        return target.spew(b''.join(to_gif(pictures, scale or 4, Colours.chosen(colors))))
    # The coordinates that import takes: RLE keeps nothing of the empty margin.
    x0, y0, _, _ = grid.bounds()
    ports = ' '.join(f'{p.name}={p.at[0] - x0},{p.at[1] - y0}' for p in shape.ports.values())
    comments = [name]
    if ports:
        comments.append(f'ports: {ports}')
    if source:
        comments.append(f'source: {source}')
    comments.append(f'made with wirematrix: {HOME}')
    write_pattern(target, grid, comments, Colours.chosen(colors))
    return target


def render_entity(
    entity: Entity | Circuit,
    target: str | File | None = None,
    variant: int = 0,
    leads: int = 4,
    generations: int = 0,
    until: int | None = None,
    step: int = 1,
    scale: int | None = None,
    colors: str = '',
    source: str = '',
) -> File:
    """Write an element or a circuit with its inputs that are set, after some generations.

    The suffix of the target is one of FORMATS. A .gif goes on until a later generation, with a picture each
    step of them. Without until it ends when each output could get its first signal. The scale is the size of a
    cell of a .gif or .png, in pixels. A .txt file has the diagram, as in a Shape: with the
    electrons on the wires, but neither leads nor the signals of the inputs. A .mmd file is a flowchart of Mermaid,
    with the elements and what is connected to what, and a .svg file a drawing, with the elements in their places and the ways of the wires, so all
    the rest has no meaning there. A .v file is Verilog, for a
    chip whose inputs and outputs are the ones of the circuit and its lights. It is made of the cells in a .wireworld.v file, and of the
    elements, without their cells and wires, in a .model.v file.

    The colors, as head=white,tail=#0080ff, are for .gif, .png and .rle, and the source, a link to where the circuit comes from,
    for a comment in .rle.
    """
    if target is not None and path(target).extname == 'mmd':
        return path(target).spew(to_mermaid(entity), 'UTF-8')
    if target is not None and path(target).extname == 'svg':
        circuit = entity if isinstance(entity, Circuit) else alone(entity.instance)
        return path(target).spew(to_svg(circuit), 'UTF-8')
    if target is not None and str(target).endswith('.model.v'):
        circuit = entity if isinstance(entity, Circuit) else alone(entity.instance)
        return path(target).spew(to_verilog_model(circuit), 'UTF-8')
    name = entity.element.name
    signals = [port for port, on in entity.input.items() if on]
    shape = entity.element.variants[variant]
    return write_shape(
        target or f'{name}.rle', name, shape, signals, leads, generations, until, step, scale, colors, source
    )
