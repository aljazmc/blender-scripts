"""cyberpunk-butterfly06: through neon fog, headlights on.

The scene, colors and flight of cyberpunk-butterfly00 on a hazy night: glowing
fog rolls over the grid and the butterfly sweeps two cyan beams through it.
Shows off:
- EEVEE volumetrics: a box of haze over the grid whose fog banks are a 4D
  noise that drifts with a keyframed clock, thin out with height and glow
  faintly violet themselves;
- lights that scatter in volumes: spot lights parented to the butterfly,
  whose beams turn and bank with it, and a pink point light in its body;
- volumetric shadows, so the wings cut shadows into the lit haze.
"""

import math

import bmesh
import bpy
from mathutils import Vector

from butterfly00 import (
    CENTER_X, CENTER_Y, FPS, FRAMES, add_butterfly, add_camera, add_world,
    animate, clear_scene, color, map_range, math_node, new_material,
    new_object, node, setup_scene, to_3d,
)


# --- fog and light ---------------------------------------------------------

FOG_SIZE = 120.0  # meters across the box of haze over the grid
FOG_HEIGHT = 8.0


def clock(tree):
    """Seconds since the first frame, keyframed on every frame: shaders have
    no time input of their own."""
    socket = node(tree, "ShaderNodeValue").outputs[0]
    for frame in range(1, FRAMES + 1):
        socket.default_value = (frame - 1) / FPS
        socket.keyframe_insert("default_value", frame=frame)
    return socket


def fog_material():
    """Thin haze for the beams, and fog banks that drift across the grid,
    thin out with height and glow a little."""
    material, tree = new_material("Fog")
    t = clock(tree)
    coordinates = node(tree, "ShaderNodeTexCoord").outputs["Object"]
    position = node(tree, "ShaderNodeNewGeometry").outputs["Position"]
    wind = node(tree, "ShaderNodeCombineXYZ",
                [("X", math_node(tree, 'MULTIPLY', t, 0.9)),
                 ("Y", math_node(tree, 'MULTIPLY', t, -0.4))]).outputs[0]
    drifted = node(tree, "ShaderNodeVectorMath", [(0, position), (1, wind)],
                   operation='ADD').outputs[0]
    billows = node(tree, "ShaderNodeTexNoise",
                   [("Vector", drifted),
                    ("W", math_node(tree, 'MULTIPLY', t, 0.12)),
                    ("Scale", 0.18), ("Detail", 4.0), ("Roughness", 0.6)],
                   noise_dimensions='4D').outputs["Fac"]
    height = node(tree, "ShaderNodeSeparateXYZ",
                  [(0, position)]).outputs["Z"]
    banks = math_node(tree, 'MULTIPLY',
                      map_range(tree, billows, 0.42, 0.72, 0.0, 1.0),
                      map_range(tree, height, 0.0, 2.2, 1.0, 0.0,
                                'SMOOTHSTEP'))
    # and nothing at the box's sides, so it has no visible edges
    edge = node(tree, "ShaderNodeVectorMath", [(0, coordinates)],
                operation='LENGTH').outputs["Value"]
    edge = map_range(tree, edge, 0.8, 1.0, 1.0, 0.0, 'SMOOTHSTEP')
    density = math_node(tree, 'MULTIPLY', math_node(
        tree, 'MULTIPLY_ADD', banks, 0.6, 0.02), edge)
    fog = node(tree, "ShaderNodeVolumePrincipled",
               [("Color", color("#e6d0ff")), ("Density", density),
                ("Anisotropy", 0.45), ("Emission Color", color("#7a00ff")),
                ("Emission Strength",
                 math_node(tree, 'MULTIPLY', banks, 0.15))])
    output = node(tree, "ShaderNodeOutputMaterial")
    tree.links.new(fog.outputs[0], output.inputs["Volume"])
    # the box's faces themselves are not there
    clear = node(tree, "ShaderNodeBsdfTransparent")
    tree.links.new(clear.outputs[0], output.inputs["Surface"])
    return material


def add_fog():
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    mesh = bpy.data.meshes.new("Fog")
    bm.to_mesh(mesh)
    bm.free()
    fog = new_object("Fog", mesh, material=fog_material())
    fog.scale = (FOG_SIZE / 2, FOG_SIZE / 2, FOG_HEIGHT / 2)
    fog.location = (0, 0, FOG_HEIGHT / 2 - 0.05)
    fog.visible_shadow = False


def add_spot(name, energy, light_color, size, blend, location, rotation,
             parent=None):
    light = bpy.data.lights.new(name, 'SPOT')
    light.energy = energy
    light.color = light_color[:3]
    light.spot_size = size
    light.spot_blend = blend
    light.shadow_soft_size = 0.02
    light.volume_factor = 5.0
    obj = bpy.data.objects.new(name, light)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def headlights(butterfly):
    """Two beams from the head, aimed a little down ahead, and a glow in the
    body."""
    head = to_3d((CENTER_X, CENTER_Y - 106))
    for side in (-1, 1):
        add_spot("Headlight " + "LR"[side > 0], 2500.0, color("#7af6ff"),
                 math.radians(22), 0.35,
                 head + Vector((side * 0.06, 0.08, 0.02)),
                 (math.radians(78), 0, math.radians(-side * 6)), butterfly)
    glow = bpy.data.lights.new("Body Glow", 'POINT')
    glow.energy = 60.0
    glow.color = color("#ff2975")[:3]
    glow.shadow_soft_size = 0.3
    glow.volume_factor = 4.0
    obj = bpy.data.objects.new("Body Glow", glow)
    bpy.context.collection.objects.link(obj)
    obj.parent = butterfly
    obj.location = (0, 0, 0.15)


def fog_and_light(scene, butterfly):
    eevee = scene.eevee
    eevee.volumetric_start = 0.5
    eevee.volumetric_end = 90.0
    eevee.volumetric_tile_size = '4'
    eevee.volumetric_samples = 96
    eevee.use_volumetric_shadows = True
    eevee.volumetric_shadow_samples = 32
    add_fog()
    # the moonless sky barely lights the haze, the butterfly does
    for light in bpy.data.lights:
        light.volume_factor = 0.12
    headlights(butterfly)


def butterfly06():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    butterfly, wings = add_butterfly()
    fog_and_light(scene, butterfly)
    camera = add_camera()
    animate(butterfly, wings, camera)
    scene.frame_set(1)
