"""cyberpunk-butterfly01: the butterfly as a glitching hologram.

The scene, colors and flight of cyberpunk-butterfly00, with the butterfly
projected as a hologram. Shows off:
- the Wireframe modifier: the wings' triangles become glowing struts over a
  see-through membrane, the body a latitude-longitude cage;
- blended transparency in EEVEE, with Fresnel rims from Layer Weight;
- a Geometry Nodes glitch, driven by the Scene Time node, that tears the
  wings into slices sliding sideways in short bursts;
- shaders animated through a keyframed clock: scanlines rolling up the world
  and a scanning band that sweeps from head to tail.
"""

import math

import bpy

from butterfly00 import (
    FPS, FRAMES, add_butterfly, add_camera, add_world, animate, clear_scene,
    map_range, math_node, node, setup_scene,
)


# --- hologram --------------------------------------------------------------

def clock(tree):
    """Seconds since the first frame, keyframed on every frame: shaders have
    no time input of their own."""
    socket = node(tree, "ShaderNodeValue").outputs[0]
    for frame in range(1, FRAMES + 1):
        socket.default_value = (frame - 1) / FPS
        socket.keyframe_insert("default_value", frame=frame)
    return socket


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


def hologram_shader(material, space, strength, opacity, paint=None):
    """Emission seen through: opaque at the rims and in the scanning band,
    striped by scanlines, flickering now and then. space is the object whose
    coordinates the band sweeps along, the same for every part."""
    if paint is None:
        tree, paint = strip_shader(material)
    else:
        tree = material.node_tree
    t = clock(tree)

    position = node(tree, "ShaderNodeNewGeometry").outputs["Position"]
    height = node(tree, "ShaderNodeSeparateXYZ", [(0, position)]).outputs["Z"]
    lines = math_node(tree, 'SINE', math_node(
        tree, 'MULTIPLY_ADD', height, 2 * math.pi * 24,
        math_node(tree, 'MULTIPLY', t, -14.0)))
    lines = map_range(tree, lines, -1.0, 1.0, 0.3, 1.0)

    coordinates = node(tree, "ShaderNodeTexCoord", object=space)
    along = node(tree, "ShaderNodeSeparateXYZ",
                 [(0, coordinates.outputs["Object"])]).outputs["Y"]
    sweep = math_node(tree, 'MULTIPLY_ADD',
                      math_node(tree, 'FRACT', math_node(tree, 'DIVIDE', t,
                                                         2.0)),
                      -3.4, 1.7)
    band = map_range(tree, math_node(tree, 'ABSOLUTE', math_node(
        tree, 'SUBTRACT', along, sweep)), 0.0, 0.22, 1.0, 0.0, 'SMOOTHSTEP')

    rim = node(tree, "ShaderNodeLayerWeight", [("Blend", 0.35)]).outputs[
        "Facing"]
    flicker = node(tree, "ShaderNodeTexNoise",
                   [("W", math_node(tree, 'MULTIPLY', t, 5.0)),
                    ("Scale", 1.0), ("Detail", 0.0)],
                   noise_dimensions='1D').outputs["Fac"]
    flicker = map_range(tree, flicker, 0.28, 0.42, 0.12, 1.0)

    alpha = math_node(tree, 'ADD', math_node(tree, 'MULTIPLY', lines,
                                             opacity),
                      math_node(tree, 'MULTIPLY_ADD', rim, 0.8, band))
    alpha = math_node(tree, 'MINIMUM', math_node(tree, 'MULTIPLY', alpha,
                                                 flicker), 1.0)
    glow = math_node(tree, 'MULTIPLY', math_node(
        tree, 'MULTIPLY_ADD', band, 3.0, lines), strength)

    emission = node(tree, "ShaderNodeEmission", [("Color", paint),
                                                 ("Strength", glow)])
    clear = node(tree, "ShaderNodeBsdfTransparent")
    mix = node(tree, "ShaderNodeMixShader", [(0, alpha)])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(emission.outputs[0], mix.inputs[2])
    output = node(tree, "ShaderNodeOutputMaterial")
    tree.links.new(mix.outputs[0], output.inputs["Surface"])
    material.surface_render_method = 'BLENDED'
    material.use_transparency_overlap = True


def glitch_group():
    """Geometry Nodes: in short bursts, the geometry is cut into slices
    across the body axis that jump sideways, a new jump every frame."""
    tree = bpy.data.node_groups.new("Glitch", "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out='INPUT',
                              socket_type='NodeSocketGeometry')
    tree.interface.new_socket("Geometry", in_out='OUTPUT',
                              socket_type='NodeSocketGeometry')
    group_input = tree.nodes.new("NodeGroupInput")
    group_output = tree.nodes.new("NodeGroupOutput")

    time = node(tree, "GeometryNodeInputSceneTime")
    burst = node(tree, "ShaderNodeTexNoise",
                 [("W", math_node(tree, 'MULTIPLY',
                                  time.outputs["Seconds"], 2.5)),
                  ("Scale", 1.0), ("Detail", 0.0)],
                 noise_dimensions='1D').outputs["Fac"]
    burst = math_node(tree, 'GREATER_THAN', burst, 0.63)

    position = node(tree, "GeometryNodeInputPosition").outputs[0]
    along = node(tree, "ShaderNodeSeparateXYZ", [(0, position)]).outputs["Y"]
    piece = math_node(tree, 'FLOOR', math_node(tree, 'MULTIPLY', along, 9.0))
    shift = node(tree, "FunctionNodeRandomValue",
                 [("Min", -0.18), ("Max", 0.18), ("ID", piece),
                  ("Seed", time.outputs["Frame"])], data_type='FLOAT')
    shift = math_node(tree, 'MULTIPLY', shift.outputs[0], burst)
    offset = node(tree, "ShaderNodeCombineXYZ", [("X", shift)])
    moved = node(tree, "GeometryNodeSetPosition",
                 [("Geometry", group_input.outputs[0]),
                  ("Offset", offset.outputs[0])])
    tree.links.new(moved.outputs[0], group_output.inputs[0])
    return tree


def hologram(butterfly):
    # the struts are painted like the surfaces they come from, but brighter
    wires = {}
    for name in ("Wing", "Wing Rim", "Body", "Head"):
        wires[name] = bpy.data.materials[name].copy()
        wires[name].name = name + " Wire"
    for name, strength, opacity in (("Wing", 0.9, 0.12),
                                    ("Wing Rim", 2.2, 1.0),
                                    ("Body", 1.0, 0.25), ("Head", 1.0, 0.25),
                                    ("Antennae", 2.0, 0.9),
                                    ("Wing Wire", 1.8, 0.85),
                                    ("Wing Rim Wire", 2.2, 1.0),
                                    ("Body Wire", 1.6, 0.9),
                                    ("Head Wire", 1.6, 0.9)):
        hologram_shader(bpy.data.materials[name], butterfly, strength,
                        opacity)

    glitch = glitch_group()
    for part in butterfly.children:
        if part.type != 'MESH' or part.name == "Antennae":
            continue
        wing = "Wing" in part.name
        if wing:
            modifier = part.modifiers.new("Glitch", 'NODES')
            modifier.node_group = glitch
        # struts along every edge, kept on top of the surface they come from
        frame = part.modifiers.new("Wireframe", 'WIREFRAME')
        frame.thickness = 0.0035 if wing else 0.003
        frame.use_replace = False
        frame.use_even_offset = True
        materials = part.data.materials
        frame.material_offset = len(materials)
        for material in list(materials):
            materials.append(wires[material.name])


def butterfly01():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    butterfly, wings = add_butterfly()
    hologram(butterfly)
    camera = add_camera()
    animate(butterfly, wings, camera)
    scene.frame_set(1)
