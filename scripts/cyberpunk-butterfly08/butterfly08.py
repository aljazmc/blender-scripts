"""cyberpunk-butterfly08: a neon comic book.

The scene, colors and flight of cyberpunk-butterfly00, drawn like a comic:
flat cel shading in hard bands, halftone dots in the shadows and inked
outlines that swell and thin like a brush. Shows off:
- Shader to RGB, which only EEVEE has: the lighting becomes a value that a
  constant Color Ramp cuts into toon bands;
- screen-space halftone from Window coordinates, whose dots grow where the
  light falls off;
- Freestyle line rendering on top of EEVEE, with a calligraphic, tapered line
  style that inks the butterfly's silhouette, creases and the sun's stripes.
"""

import math

import bpy

from butterfly00 import (
    add_butterfly, add_camera, add_world, animate, clear_scene, color,
    map_range, math_node, mix_color, node, setup_scene,
)


# --- comic -----------------------------------------------------------------

HALFTONE_CELLS = 110  # dots across the picture's height
INK = "#12002a"


def strip_shader(material):
    """Remove the reference's shader and output from a material, and return
    its node tree and the paint (socket or color) its shader got."""
    tree = material.node_tree
    shader = next(n for n in tree.nodes
                  if n.bl_idname == "ShaderNodeBsdfPrincipled")
    base = shader.inputs["Base Color"]
    paint = (base.links[0].from_socket if base.is_linked
             else tuple(base.default_value))
    for old in [n for n in tree.nodes if n.bl_idname in (
            "ShaderNodeBsdfPrincipled", "ShaderNodeOutputMaterial")]:
        tree.nodes.remove(old)
    return tree, paint


def halftone(tree, light):
    """1 inside a halftone dot: dots on a screen-space grid, as big as the
    light is weak."""
    window = node(tree, "ShaderNodeTexCoord").outputs["Window"]
    split = node(tree, "ShaderNodeSeparateXYZ", [(0, window)])
    aspect = 16 / 9
    # a grid turned by 45 degrees, as halftone screens are
    x = math_node(tree, 'MULTIPLY', split.outputs["X"],
                  HALFTONE_CELLS * aspect)
    y = math_node(tree, 'MULTIPLY', split.outputs["Y"], HALFTONE_CELLS)
    u = math_node(tree, 'ADD', x, y)
    v = math_node(tree, 'SUBTRACT', x, y)
    cell = node(tree, "ShaderNodeCombineXYZ", [
        ("X", math_node(tree, 'SUBTRACT', math_node(tree, 'FRACT', u), 0.5)),
        ("Y", math_node(tree, 'SUBTRACT', math_node(tree, 'FRACT', v), 0.5))])
    distance = node(tree, "ShaderNodeVectorMath", [(0, cell.outputs[0])],
                    operation='LENGTH').outputs["Value"]
    radius = map_range(tree, light, 0.0, 0.5, 0.5, 0.0)
    return math_node(tree, 'LESS_THAN', distance, radius)


def toon_shader(material, glow):
    """Flat paint in three bands of light, with halftone in the darkest."""
    tree, paint = strip_shader(material)
    lit = node(tree, "ShaderNodeBsdfDiffuse",
               [("Color", (1.0, 1.0, 1.0, 1.0))])
    captured = node(tree, "ShaderNodeShaderToRGB")
    tree.links.new(lit.outputs[0], captured.inputs[0])
    light = node(tree, "ShaderNodeRGBToBW",
                 [(0, captured.outputs["Color"])]).outputs[0]

    bands = node(tree, "ShaderNodeValToRGB", [(0, light)])
    ramp = bands.color_ramp
    ramp.interpolation = 'CONSTANT'
    ramp.elements[0].position, ramp.elements[0].color = 0.0, (0.35,) * 3 + (1,)
    ramp.elements[1].position, ramp.elements[1].color = 0.55, (1.0,) * 4
    middle = ramp.elements.new(0.18)
    middle.color = (0.68, 0.68, 0.68, 1.0)

    shaded = node(tree, "ShaderNodeMix", [(0, 1.0), (6, paint),
                                          (7, bands.outputs["Color"])],
                  data_type='RGBA', blend_type='MULTIPLY')
    inked = mix_color(tree, halftone(tree, light), shaded.outputs[2],
                      color(INK))
    emission = node(tree, "ShaderNodeEmission", [("Color", inked),
                                                 ("Strength", glow)])
    output = node(tree, "ShaderNodeOutputMaterial")
    tree.links.new(emission.outputs[0], output.inputs["Surface"])


def ink_lines(scene):
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = 'RELATIVE'  # scales with resolution
    scene.render.line_thickness = 1.0
    settings = bpy.context.view_layer.freestyle_settings
    settings.crease_angle = math.radians(140)
    lineset = settings.linesets[0] if settings.linesets else \
        settings.linesets.new("Ink")
    lineset.select_silhouette = True
    lineset.select_border = True
    lineset.select_crease = True
    style = lineset.linestyle
    style.color = color(INK)[:3]
    style.thickness = 3.0
    style.caps = 'ROUND'
    style.chaining = 'PLAIN'
    # thin at both ends, thick in the middle, and wider across one direction
    taper = style.thickness_modifiers.new("Taper", 'ALONG_STROKE')
    taper.mapping = 'CURVE'
    curve = taper.curve
    curve.curves[0].points[0].location = (0.0, 0.25)
    curve.curves[0].points[1].location = (1.0, 0.25)
    curve.curves[0].points.new(0.5, 1.0)
    curve.update()
    brush = style.thickness_modifiers.new("Brush", 'CALLIGRAPHY')
    brush.orientation = math.radians(60)
    brush.thickness_min = 1.0
    brush.thickness_max = 4.0


def comic(scene):
    for name, glow in (("Wing", 1.15), ("Body", 1.2), ("Head", 1.2)):
        toon_shader(bpy.data.materials[name], glow)
    ink_lines(scene)


def butterfly08():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    butterfly, wings = add_butterfly()
    comic(scene)
    camera = add_camera()
    animate(butterfly, wings, camera)
    scene.frame_set(1)
