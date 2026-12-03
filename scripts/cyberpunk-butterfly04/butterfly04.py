"""cyberpunk-butterfly04: light trails.

The scene, colors and flight of cyberpunk-butterfly00, leaving light behind:
contrails stream from the wing tips, a curtain of light hangs from the
flight path down to the grid, and sparks rain from the trails. Shows off:
- meshes built along the flight path with a custom "birth" attribute: the
  time the butterfly passed each point, which shaders turn into an age;
- shaders animated through a keyframed clock that fade, recolor and cut off
  the trails as they age, so a static mesh draws the whole animation;
- Geometry Nodes particles without a simulation: points scattered over the
  trails fall and shrink by their age, from Scene Time;
- EEVEE motion blur on the flapping wings.
"""

import math

import bpy
from mathutils import Euler, Vector

from butterfly00 import (
    FPS, FRAMES, SECONDS, add_butterfly, add_camera, add_world, animate,
    clear_scene, color, emission_material, flight_path, map_range, math_node,
    mix_color, new_material, new_object, node, setup_scene,
)


# --- light trails ----------------------------------------------------------

TRAIL_SAMPLES = 900  # over the whole flight
CONTRAIL_SECONDS = 1.6
CURTAIN_SECONDS = 2.6
SPARK_SECONDS = 1.2
WING_TIP = Vector((1.75, 0.55, 0.25))  # where a contrail starts, body space


def pose(t):
    """Location and rotation of the butterfly at time t, as animate() sets
    them, without the bobbing of the wing beats."""
    dt = 1 / FPS
    position = flight_path(t)
    velocity = (flight_path(t + dt) - flight_path(t - dt)) / (2 * dt)
    acceleration = (flight_path(t + dt) - 2 * position
                    + flight_path(t - dt)) / (dt * dt)
    speed = velocity.xy.length
    turn = (velocity.x * acceleration.y
            - velocity.y * acceleration.x) / max(speed, 1e-6)
    rotation = Euler((math.radians(12) + math.atan2(velocity.z, speed),
                      -0.5 * math.atan(turn / 9.81),
                      math.atan2(-velocity.x, velocity.y)), 'YXZ')
    return position, rotation.to_matrix()


def clock(tree):
    """Seconds since the first frame, keyframed on every frame: shaders have
    no time input of their own."""
    socket = node(tree, "ShaderNodeValue").outputs[0]
    for frame in range(1, FRAMES + 1):
        socket.default_value = (frame - 1) / FPS
        socket.keyframe_insert("default_value", frame=frame)
    return socket


def age(tree, now):
    """Seconds since the butterfly passed, from the "birth" attribute."""
    birth = node(tree, "ShaderNodeAttribute", attribute_name="birth",
                 attribute_type='GEOMETRY').outputs["Fac"]
    return math_node(tree, 'FLOORED_MODULO',
                     math_node(tree, 'SUBTRACT', now, birth), SECONDS)


def fading_material(name, seconds, colors, strength, height=None):
    """Emission that runs through colors as it ages and fades out after
    seconds; with height, also fades towards the grid in bands."""
    material, tree = new_material(name)
    old = age(tree, clock(tree))
    young = map_range(tree, old, 0.0, seconds, 1.0, 0.0)
    surface = colors[0]
    for index, paint in enumerate(colors[1:], 1):
        surface = mix_color(tree, map_range(
            tree, old, seconds * (index - 1) / (len(colors) - 1),
            seconds * index / (len(colors) - 1)), surface, paint)
    alpha = math_node(tree, 'POWER', young, 1.6)
    if height is not None:
        position = node(tree, "ShaderNodeNewGeometry").outputs["Position"]
        z = node(tree, "ShaderNodeSeparateXYZ", [(0, position)]).outputs["Z"]
        top = node(tree, "ShaderNodeAttribute", attribute_name="top",
                   attribute_type='GEOMETRY').outputs["Fac"]
        up = map_range(tree, math_node(tree, 'DIVIDE', z, top), 0.0, 1.0,
                       0.0, 1.0)
        surface = mix_color(tree, up, color("#ff2975"), color("#ffd319"))
        # cut into bands like the sun, which get thinner towards the grid
        band = math_node(tree, 'GREATER_THAN', math_node(
            tree, 'FRACT', math_node(tree, 'MULTIPLY', up, 9.0)),
            math_node(tree, 'MULTIPLY_ADD', up, -0.6, 0.75))
        alpha = math_node(tree, 'MULTIPLY', alpha, math_node(
            tree, 'MULTIPLY', band, math_node(tree, 'POWER', up, 2.0)))
    emission = node(tree, "ShaderNodeEmission",
                    [("Color", surface), ("Strength", strength)])
    clear = node(tree, "ShaderNodeBsdfTransparent")
    mix = node(tree, "ShaderNodeMixShader", [(0, alpha)])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(emission.outputs[0], mix.inputs[2])
    output = node(tree, "ShaderNodeOutputMaterial")
    tree.links.new(mix.outputs[0], output.inputs["Surface"])
    material.surface_render_method = 'BLENDED'
    return material


def trail_mesh(name, rings, births, tops=None):
    """Mesh of a list of rings of points, joined into quads, every point
    holding the birth (and top) of its ring."""
    mesh = bpy.data.meshes.new(name)
    sides = len(rings[0])
    closed = sides > 2
    verts = [point for ring in rings for point in ring]
    faces = []
    for index in range(len(rings) - 1):
        a, b = index * sides, (index + 1) * sides
        for i in range(sides if closed else sides - 1):
            j = (i + 1) % sides
            faces.append((a + i, a + j, b + j, b + i))
    mesh.from_pydata(verts, [], faces)
    for attribute, values in (("birth", births), ("top", tops)):
        if values is None:
            continue
        layer = mesh.attributes.new(attribute, 'FLOAT', 'POINT')
        layer.data.foreach_set("value", [v for v in values
                                         for _ in range(sides)])
    mesh.shade_smooth()
    return mesh


def spark_group(material):
    """Geometry Nodes: sparks shed by the trails, that fall and shrink."""
    tree = bpy.data.node_groups.new("Sparks", "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out='INPUT',
                              socket_type='NodeSocketGeometry')
    tree.interface.new_socket("Geometry", in_out='OUTPUT',
                              socket_type='NodeSocketGeometry')
    group_input = tree.nodes.new("NodeGroupInput").outputs[0]
    group_output = tree.nodes.new("NodeGroupOutput").inputs[0]

    seconds = node(tree, "GeometryNodeInputSceneTime").outputs["Seconds"]
    birth = node(tree, "GeometryNodeInputNamedAttribute", [("Name", "birth")],
                 data_type='FLOAT').outputs["Attribute"]
    old = math_node(tree, 'FLOORED_MODULO',
                    math_node(tree, 'SUBTRACT', seconds, birth), SECONDS)

    points = node(tree, "GeometryNodeDistributePointsOnFaces",
                  [("Mesh", group_input), ("Density", 120.0), ("Seed", 4)])
    points = node(tree, "GeometryNodeDeleteGeometry",
                  [("Geometry", points.outputs["Points"]),
                   ("Selection", math_node(tree, 'GREATER_THAN', old,
                                           SPARK_SECONDS))]).outputs[0]
    identity = node(tree, "GeometryNodeInputID").outputs[0]
    drift = node(tree, "FunctionNodeRandomValue",
                 [("Min", (-0.6, -0.6, -0.2)), ("Max", (0.6, 0.6, 0.5)),
                  ("ID", identity)], data_type='FLOAT_VECTOR').outputs[0]
    fall = node(tree, "ShaderNodeCombineXYZ", [
        ("Z", math_node(tree, 'MULTIPLY', math_node(tree, 'POWER', old, 2.0),
                        -1.4))]).outputs[0]
    offset = node(tree, "ShaderNodeVectorMath", [(0, drift), ("Scale", old)],
                  operation='SCALE').outputs[0]
    offset = node(tree, "ShaderNodeVectorMath", [(0, offset), (1, fall)],
                  operation='ADD')
    points = node(tree, "GeometryNodeSetPosition",
                  [("Geometry", points), ("Offset", offset.outputs[0])])

    spark = node(tree, "GeometryNodeMeshIcoSphere", [("Radius", 0.018),
                                                    ("Subdivisions", 1)])
    size = map_range(tree, old, 0.0, SPARK_SECONDS, 1.0, 0.0)
    sparks = node(tree, "GeometryNodeInstanceOnPoints",
                  [("Points", points.outputs[0]),
                   ("Instance", spark.outputs["Mesh"]),
                   ("Scale", node(tree, "ShaderNodeCombineXYZ",
                                  [("X", size), ("Y", size),
                                   ("Z", size)]).outputs[0])])
    sparks = node(tree, "GeometryNodeRealizeInstances",
                  [("Geometry", sparks.outputs[0])])
    sparks = node(tree, "GeometryNodeSetMaterial",
                  [("Geometry", sparks.outputs[0]), ("Material", material)])

    joined = node(tree, "GeometryNodeJoinGeometry")
    tree.links.new(sparks.outputs[0], joined.inputs[0])
    tree.links.new(group_input, joined.inputs[0])
    tree.links.new(joined.outputs[0], group_output)
    return tree


def add_trails():
    births = [SECONDS * i / TRAIL_SAMPLES for i in range(TRAIL_SAMPLES + 1)]
    poses = [pose(t) for t in births]

    contrail = fading_material(
        "Contrail", CONTRAIL_SECONDS,
        [color("#00f0ff"), color("#7a00ff"), color("#ff2975")], 5.0)
    sparks = spark_group(emission_material("Spark", color("#ffd319"), 8.0))
    for side, name in ((-1, "Contrail L"), (1, "Contrail R")):
        tip = Vector((side * WING_TIP.x, WING_TIP.y, WING_TIP.z))
        rings = []
        for (position, rotation) in poses:
            center = position + rotation @ tip
            across, up = rotation.col[0], rotation.col[2]
            rings.append([center + 0.028 * (math.cos(a) * across
                                            + math.sin(a) * up)
                          for a in (2 * math.pi * i / 6 for i in range(6))])
        trail = new_object(name, trail_mesh(name, rings, births),
                           material=contrail)
        trail.visible_shadow = False  # light, which casts no shadows
        trail.modifiers.new("Sparks", 'NODES').node_group = sparks
        trail.data.materials.append(bpy.data.materials["Spark"])

    # a wall of light from the path down to the grid
    rings, tops = [], []
    for position, rotation in poses:
        top = position + rotation @ Vector((0, -0.4, -0.05))
        rings.append([Vector((top.x, top.y, 0.0)), top])
        tops.append(top.z)
    curtain = fading_material("Curtain", CURTAIN_SECONDS, [color("#ff2975")],
                              1.6, height=True)
    wall = new_object("Curtain", trail_mesh("Curtain", rings, births, tops),
                      material=curtain)
    wall.visible_shadow = False


def butterfly04():
    clear_scene()
    scene = setup_scene()
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45
    # the shadows of every step of the blur have to fit at once
    scene.eevee.shadow_pool_size = '1024'
    add_world(scene)
    butterfly, wings = add_butterfly()
    add_trails()
    camera = add_camera()
    animate(butterfly, wings, camera)
    scene.frame_set(1)
