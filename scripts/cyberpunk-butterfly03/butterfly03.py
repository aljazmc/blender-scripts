"""cyberpunk-butterfly03: a butterfly of lightning.

The scene, colors and flight of cyberpunk-butterfly00, with wings made only
of electricity: their outline is a crackling arc, branching bolts race over
the wing's triangles towards the body, and now and then lightning strikes
- Geometry Nodes on curves: Mesh to Curve, Resample, 4D noise jitter and
  Curve to Mesh turn edges into arcs;
- Shortest Edge Paths with a random edge cost, rolled anew every other frame,
  and Edge Paths to Curves: forking bolts that follow the mesh like real
  lightning follows the path of least resistance;
- Object Info, so another object's geometry follows the butterfly: the
  strikes are built in world space from its location;
- keyframed node values inside a node group, a world and a material, which
  fire the strikes and the flashes that go with them.
"""

import math

import bpy

from butterfly00 import (
    FPS, FRAMES, add_butterfly, add_camera, add_world, animate, clear_scene,
    color, emission_material, map_range, math_node, mix_color, new_material,
    new_object, node, setup_scene,
)


# --- lightning -------------------------------------------------------------

# (second, frames) of each strike
STRIKES = ((0.9, 5), (2.5, 4), (3.2, 6), (4.9, 4), (6.1, 5), (6.6, 3),
           (8.1, 6), (9.3, 4))
FLASH = (1.0, 0.55, 0.9, 0.35, 0.7, 0.2)  # brightness over a strike's frames


def strike_frames():
    """{frame: (flash, seed)} of the frames during a strike: the bolt jumps
    to a new shape every other frame."""
    frames = {}
    for number, (second, length) in enumerate(STRIKES):
        first = round(second * FPS) + 1
        for step in range(length):
            frames[first + step] = (FLASH[step], 7 * number + step // 2)
    return frames


def key_every_frame(socket, values):
    """Keyframe socket.default_value on every frame, values(frame)."""
    for frame in range(1, FRAMES + 1):
        socket.default_value = values(frame)
        socket.keyframe_insert("default_value", frame=frame)


def geometry_group(name):
    tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out='INPUT',
                              socket_type='NodeSocketGeometry')
    tree.interface.new_socket("Geometry", in_out='OUTPUT',
                              socket_type='NodeSocketGeometry')
    return (tree, tree.nodes.new("NodeGroupInput").outputs[0],
            tree.nodes.new("NodeGroupOutput").inputs[0])


def jitter(tree, curves, seconds, scale, amount, taper=None):
    """Offset curve points by 4D noise that changes on every frame."""
    position = node(tree, "GeometryNodeInputPosition").outputs[0]
    noise = node(tree, "ShaderNodeTexNoise",
                 [("Vector", position),
                  ("W", math_node(tree, 'MULTIPLY', seconds, 30.0)),
                  ("Scale", scale), ("Detail", 3.0), ("Roughness", 0.6)],
                 noise_dimensions='4D').outputs["Color"]
    offset = node(tree, "ShaderNodeVectorMath",
                  [(0, noise), (1, (0.5, 0.5, 0.5))],
                  operation='SUBTRACT').outputs[0]
    if taper is not None:
        amount = math_node(tree, 'MULTIPLY', taper, amount)
    offset = node(tree, "ShaderNodeVectorMath",
                  [(0, offset), ("Scale", amount)], operation='SCALE')
    return node(tree, "GeometryNodeSetPosition",
                [("Geometry", curves), ("Offset", offset.outputs[0])])


def tube(tree, curves, radius, material):
    profile = node(tree, "GeometryNodeCurvePrimitiveCircle",
                   [("Resolution", 5), ("Radius", radius)])
    mesh = node(tree, "GeometryNodeCurveToMesh",
                [("Curve", curves), ("Profile Curve", profile.outputs[0])])
    return node(tree, "GeometryNodeSetMaterial",
                [("Geometry", mesh.outputs[0]), ("Material", material)])


def arc_material():
    """Cyan at the body to violet at the wing tips, like the wings were."""
    material, tree = new_material("Arc")
    coordinates = node(tree, "ShaderNodeTexCoord")
    distance = node(tree, "ShaderNodeVectorMath",
                    [(0, coordinates.outputs["Object"])],
                    operation='LENGTH').outputs["Value"]
    surface = mix_color(tree, map_range(tree, distance, 0.3, 2.0),
                        color("#7af6ff"), color("#7a00ff"))
    shader = node(tree, "ShaderNodeEmission", [("Color", surface),
                                               ("Strength", 7.0)])
    output = node(tree, "ShaderNodeOutputMaterial")
    tree.links.new(shader.outputs[0], output.inputs["Surface"])
    return material


def lightning_group(arc):
    """Geometry Nodes: the membrane (material 0) stays, its outline turns
    into an arc and bolts fork over it towards the wing's root."""
    tree, group_input, group_output = geometry_group("Lightning Wing")
    time = node(tree, "GeometryNodeInputSceneTime")
    seconds = time.outputs["Seconds"]
    tick = math_node(tree, 'FLOOR', math_node(tree, 'DIVIDE',
                                              time.outputs["Frame"], 2.0))

    index = node(tree, "GeometryNodeInputMaterialIndex").outputs[0]
    membrane = node(tree, "GeometryNodeDeleteGeometry",
                    [("Geometry", group_input),
                     ("Selection", math_node(tree, 'GREATER_THAN', index,
                                             0.5))],
                    domain='FACE').outputs[0]

    faces = node(tree, "GeometryNodeInputMeshEdgeNeighbors").outputs[0]
    outline = node(tree, "GeometryNodeMeshToCurve",
                   [("Mesh", membrane),
                    ("Selection", math_node(tree, 'COMPARE', faces, 1.0,
                                            0.5))])

    # each bolt takes the cheapest way to the root over randomly costly edges
    position = node(tree, "GeometryNodeInputPosition").outputs[0]
    distance = node(tree, "ShaderNodeVectorMath", [(0, position)],
                    operation='LENGTH').outputs["Value"]
    index = node(tree, "GeometryNodeInputIndex").outputs[0]
    cost = node(tree, "FunctionNodeRandomValue",
                [("Min", 0.01), ("Max", 1.0), ("ID", index),
                 ("Seed", tick)], data_type='FLOAT').outputs[0]
    paths = node(tree, "GeometryNodeInputShortestEdgePaths",
                 [("End Vertex", math_node(tree, 'LESS_THAN', distance,
                                           0.12)),
                  ("Edge Cost", cost)])
    starts = node(tree, "FunctionNodeRandomValue",
                  [("Probability", 0.014), ("ID", index),
                   ("Seed", math_node(tree, 'ADD', tick, 1000.0))],
                  data_type='BOOLEAN').outputs[0]
    bolts = node(tree, "GeometryNodeEdgePathsToCurves",
                 [("Mesh", membrane), ("Start Vertices", starts),
                  ("Next Vertex Index", paths.outputs["Next Vertex Index"])])

    curves = node(tree, "GeometryNodeJoinGeometry")
    tree.links.new(bolts.outputs[0], curves.inputs[0])
    tree.links.new(outline.outputs[0], curves.inputs[0])
    curves = node(tree, "GeometryNodeResampleCurve",
                  [("Curve", curves.outputs[0]), ("Mode", 'Length'),
                   ("Length", 0.018)])
    curves = jitter(tree, curves.outputs[0], seconds, 6.0, 0.07)
    curves = jitter(tree, curves.outputs[0], seconds, 30.0, 0.035)
    arcs = tube(tree, curves.outputs[0], 0.005, arc)

    joined = node(tree, "GeometryNodeJoinGeometry")
    tree.links.new(arcs.outputs[0], joined.inputs[0])
    tree.links.new(membrane, joined.inputs[0])
    tree.links.new(joined.outputs[0], group_output)
    return tree


def strike_keys(tree):
    """The "Strike" switch, on while a strike lasts, and the "Seed" that
    shapes its bolt, keyed on every frame."""
    frames = strike_frames()
    strike = node(tree, "ShaderNodeValue", label="Strike").outputs[0]
    key_every_frame(strike, lambda frame: 1.0 if frame in frames else 0.0)
    seed = node(tree, "ShaderNodeValue", label="Seed").outputs[0]
    key_every_frame(seed, lambda frame: frames.get(frame, (0, 0))[1])
    return strike, seed


def forked_bolt(tree, butterfly, seed, material):
    """A bolt from the butterfly down to the grid with a branch forking off
    it, jagged in the middle and shaped by seed. Returns the bolt and where
    it hits the grid."""
    def random(low, high, number):
        return node(tree, "FunctionNodeRandomValue",
                    [("Min", low), ("Max", high), ("ID", number),
                     ("Seed", seed)], data_type='FLOAT').outputs[0]

    def ground(around, number, spread):
        split = node(tree, "ShaderNodeSeparateXYZ", [(0, around)])
        return node(tree, "ShaderNodeCombineXYZ", [
            ("X", math_node(tree, 'ADD', split.outputs["X"],
                            random(-spread, spread, number))),
            ("Y", math_node(tree, 'ADD', split.outputs["Y"],
                            random(-spread, spread, number + 1)))
        ]).outputs[0]

    info = node(tree, "GeometryNodeObjectInfo", [("Object", butterfly)],
                transform_space='ORIGINAL')
    start = info.outputs["Location"]
    end = ground(start, 0, 1.2)
    fork = node(tree, "ShaderNodeMix", [(0, 0.45), (4, start), (5, end)],
                data_type='VECTOR').outputs[1]
    branch_end = ground(end, 2, 2.2)

    curves = node(tree, "GeometryNodeJoinGeometry")
    for begin, finish in ((start, end), (fork, branch_end)):
        line = node(tree, "GeometryNodeCurvePrimitiveLine",
                    [("Start", begin), ("End", finish)])
        tree.links.new(line.outputs[0], curves.inputs[0])
    curves = node(tree, "GeometryNodeResampleCurve",
                  [("Curve", curves.outputs[0]), ("Count", 70)])
    # jagged in the middle, pinned at both ends
    along = node(tree, "GeometryNodeSplineParameter").outputs["Factor"]
    taper = math_node(tree, 'SINE', math_node(tree, 'MULTIPLY', along,
                                              math.pi))
    seconds = math_node(tree, 'MULTIPLY', seed, 0.37)
    curves = jitter(tree, curves.outputs[0], seconds, 1.3, 1.1, taper)
    curves = jitter(tree, curves.outputs[0], seconds, 7.0, 0.18, taper)
    return tube(tree, curves.outputs[0], 0.022, material), end


def strike_group(butterfly, material):
    """Geometry Nodes for an object at the origin: while "Strike" is on, a
    forked bolt from the butterfly down to the grid, shaped by "Seed"."""
    tree, _, group_output = geometry_group("Lightning Strike")
    strike, seed = strike_keys(tree)
    bolt, end = forked_bolt(tree, butterfly, seed, material)

    ring = node(tree, "GeometryNodeCurvePrimitiveCircle",
                [("Resolution", 48), ("Radius", 0.45)])
    ring = node(tree, "GeometryNodeTransform",
                [("Geometry", ring.outputs["Curve"]), ("Translation", end)])
    ring = tube(tree, ring.outputs[0], 0.03, material)

    joined = node(tree, "GeometryNodeJoinGeometry")
    tree.links.new(ring.outputs[0], joined.inputs[0])
    tree.links.new(bolt.outputs[0], joined.inputs[0])
    off = node(tree, "GeometryNodeDeleteGeometry",
               [("Geometry", joined.outputs[0]),
                ("Selection", math_node(tree, 'LESS_THAN', strike, 0.5))])
    tree.links.new(off.outputs[0], group_output)
    return tree


def add_flashes():
    """The sky and the grid light up with every strike."""
    frames = strike_frames()

    def flash(frame):
        return 1.0 + 1.6 * frames.get(frame, (0.0,))[0]

    background = next(n for n in bpy.context.scene.world.node_tree.nodes
                      if n.bl_idname == "ShaderNodeBackground")
    key_every_frame(background.inputs["Strength"], flash)

    tree = bpy.data.materials["Ground"].node_tree
    emission = next(n for n in tree.nodes
                    if n.bl_idname == "ShaderNodeEmission")
    strength = emission.inputs["Strength"]
    brighter = node(tree, "ShaderNodeValue", label="Flash")
    key_every_frame(brighter.outputs[0], flash)
    tree.links.new(math_node(tree, 'MULTIPLY',
                             strength.links[0].from_socket,
                             brighter.outputs[0]), strength)


def lightning(butterfly):
    # the membrane is barely there: a faint, see-through glow
    tree = bpy.data.materials["Wing"].node_tree
    shader = next(n for n in tree.nodes
                  if n.bl_idname == "ShaderNodeBsdfPrincipled")
    paint = shader.inputs["Base Color"].links[0].from_socket
    output = next(n for n in tree.nodes
                  if n.bl_idname == "ShaderNodeOutputMaterial")
    tree.nodes.remove(shader)
    glow = node(tree, "ShaderNodeEmission", [("Color", paint),
                                             ("Strength", 0.8)])
    clear = node(tree, "ShaderNodeBsdfTransparent")
    mix = node(tree, "ShaderNodeMixShader", [(0, 0.12)])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(glow.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], output.inputs["Surface"])
    bpy.data.materials["Wing"].surface_render_method = 'BLENDED'

    arc = arc_material()
    wing = lightning_group(arc)
    for part in butterfly.children:
        if "Wing" in part.name:
            part.modifiers.new("Lightning", 'NODES').node_group = wing
            part.data.materials.append(arc)

    # the strikes are built in world space, by an object at the origin
    mesh = bpy.data.meshes.new("Lightning Strike")
    mesh.from_pydata([(0, 0, 0), (0.01, 0, 0), (0, 0.01, 0)], [],
                     [(0, 1, 2)])
    strikes = new_object("Lightning Strike", mesh,
                         material=emission_material(
                             "Strike", color("#e0ffff"), 9.0))
    strikes.modifiers.new("Lightning", 'NODES').node_group = strike_group(
        butterfly, strikes.data.materials[0])
    add_flashes()


def butterfly03():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    butterfly, wings = add_butterfly()
    lightning(butterfly)
    camera = add_camera()
    animate(butterfly, wings, camera)
    scene.frame_set(1)
