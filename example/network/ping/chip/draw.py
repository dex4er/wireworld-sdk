# pyright: basic, reportMissingImports=false
"""Draws the layers of echo.gds one over another, as chip.png. It is a script for KLayout: klayout -b -r draw.py"""

import pya

# The number of each layer in the files of SkyWater and its colour, from the silicon up to the highest metal.
LAYERS = [
    (65, 0x4F8F4F),  # where the transistors are
    (66, 0xD05050),  # their gates, of polysilicon
    (67, 0x6F78D8),  # the wires within a cell
    (68, 0x3FA7FF),  # the metals, from the first one
    (69, 0xE060E0),
    (70, 0x40D8C8),
    (71, 0xE8C040),
]
DRAWING = 20
SOLID, DOTTED = 0, 4

view = pya.LayoutView()
view.load_layout('echo.gds', True)
view.max_hier()
view.clear_layers()
for layer, colour in LAYERS:
    look = pya.LayerPropertiesNode()
    look.source_layer, look.source_datatype = layer, DRAWING
    look.fill_color = look.frame_color = colour
    # The power lines at the top would hide what is below them.
    look.dither_pattern = DOTTED if layer == LAYERS[-1][0] else SOLID
    view.insert_layer(view.end_layers(), look)
for name, value in (('background-color', '#181818'), ('grid-visible', 'false'), ('text-visible', 'false')):
    view.set_config(name, value)
# The part of the chip that is not empty, in micrometres.
view.save_image_with_options('chip.png', 2240, 1440, 0, 3, 0, pya.DBox(-0.5, 9, 55.5, 45), False)
