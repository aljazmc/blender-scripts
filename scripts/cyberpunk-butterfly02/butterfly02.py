"""cyberpunk-butterfly02: the butterfly suits up in nano armor.

The scene, colors and flight of cyberpunk-butterfly00. Every ten seconds,
hexagonal armor plates swarm out of the body over the wings, lock into a
plated suit that pulses with energy, then fall back towards the body.
Shows off:
- Geometry Nodes procedural modeling: a hexagonal lattice ray cast onto the
  flapping, bending wings, the Dual Mesh of the body split into cells, and
  Extrude Mesh that makes plates with glowing seams of them;
- the Scene Time node, which animates the whole build-up without a single
  keyframe, and named attributes that carry it on into the shaders;
- metallic, clear-coated plates with ray-traced reflections in EEVEE.
"""

import math

import bpy

from butterfly00 import (
    SECONDS, add_butterfly, add_camera, add_world, animate, clear_scene, color,
    emission_material, map_range, math_node, mix_color, new_material, node,
    setup_scene,
)


# --- nano armor ------------------------------------------------------------

PLATE_PITCH = 0.085  # meters between the centers of neighboring plates
PLATE_GAP = 0.86  # plate size, of the cell it covers
PLATE_THICKNESS = 0.016
REACH = 2.4  # meters from the body that the suit covers when complete


def plate_material():
    """Dark violet metal, lit up from inside by the "ring" of energy running
    over the suit and by the "landing" of a plate."""
    material, tree = new_material("Nano Plate")

    def attribute(name):
        return node(tree, "ShaderNodeAttribute", attribute_name=name,
                    attribute_type='GEOMETRY').outputs["Fac"]

    ring, landing = attribute("ring"), attribute("landing")
    glow = mix_color(tree, math_node(tree, 'MULTIPLY', landing, 2.0),
                     color("#00f0ff"), color("#ff2975"))
    shader = node(tree, "ShaderNodeBsdfPrincipled",
                  [("Base Color", color("#3a1478")), ("Metallic", 0.85),
                   ("Roughness", 0.3), ("Coat Weight", 0.5),
                   ("Coat Roughness", 0.12), ("Emission Color", glow),
                   ("Emission Strength", math_node(
                       tree, 'MULTIPLY', math_node(tree, 'MAXIMUM', ring,
                                                   landing), 2.5))])
    output = node(tree, "ShaderNodeOutputMaterial")
    tree.links.new(shader.outputs[0], output.inputs["Surface"])
    return material


def hexagon_cells(tree, membrane):
    """A hexagon centered on every point of a hexagonal lattice that hits
    the membrane when cast straight down, tilted to the membrane there."""
    columns, rows = 50, 40
    row_pitch = PLATE_PITCH * math.sqrt(3) / 2
    index = node(tree, "GeometryNodeInputIndex").outputs[0]
    column = math_node(tree, 'FLOORED_MODULO', index, columns)
    row = math_node(tree, 'FLOOR', math_node(tree, 'DIVIDE', index, columns))
    x = math_node(tree, 'MULTIPLY_ADD', math_node(
        tree, 'MULTIPLY_ADD', math_node(tree, 'FLOORED_MODULO', row, 2), 0.5,
        column), PLATE_PITCH, -columns * PLATE_PITCH / 2)
    y = math_node(tree, 'MULTIPLY_ADD', row, row_pitch, -rows * row_pitch / 2)
    above = node(tree, "ShaderNodeCombineXYZ", [("X", x), ("Y", y),
                                                ("Z", 5.0)]).outputs[0]
    points = node(tree, "GeometryNodePoints", [("Count", columns * rows),
                                               ("Position", above)])

    cast = node(tree, "GeometryNodeRaycast",
                [("Target Geometry", membrane),
                 ("Ray Direction", (0.0, 0.0, -1.0)), ("Ray Length", 10.0)])
    points = node(tree, "GeometryNodeStoreNamedAttribute",
                  [("Geometry", points.outputs[0]), ("Name", "up"),
                   ("Value", cast.outputs["Hit Normal"])],
                  data_type='FLOAT_VECTOR')
    points = node(tree, "GeometryNodeDeleteGeometry",
                  [("Geometry", points.outputs[0]),
                   ("Selection", node(tree, "FunctionNodeBooleanMath",
                                      [(0, cast.outputs["Is Hit"])],
                                      operation='NOT').outputs[0])])
    points = node(tree, "GeometryNodeSetPosition",
                  [("Geometry", points.outputs[0]),
                   ("Position", cast.outputs["Hit Position"])]).outputs[0]
    return points


def suit_reach(tree):
    """How far the suit reaches over time, as fields of a plate: "grown",
    0 out of reach to 1 in place, "out_of_reach", "ring", a ring of energy
    running outwards over the suit, and "landing", 1 - grown."""
    # how far out the suit reaches: out from 0.8 s, back from 6.8 s
    seconds = node(tree, "GeometryNodeInputSceneTime").outputs["Seconds"]
    t = math_node(tree, 'FLOORED_MODULO', seconds, SECONDS)
    reach = math_node(tree, 'SUBTRACT',
                      map_range(tree, t, 0.8, 3.8, 0.0, REACH, 'SMOOTHSTEP'),
                      map_range(tree, t, 6.8, 9.6, 0.0, REACH, 'SMOOTHSTEP'))

    # 0 for a plate still out of reach, 1 for one in place
    position = node(tree, "GeometryNodeInputPosition").outputs[0]
    distance = node(tree, "ShaderNodeVectorMath", [(0, position)],
                    operation='LENGTH').outputs["Value"]
    grown = map_range(tree, math_node(tree, 'SUBTRACT', reach, distance),
                      0.0, 0.35, 0.0, 1.0, 'SMOOTHSTEP')
    out_of_reach = math_node(tree, 'LESS_THAN', grown, 0.02)
    # a ring of energy running outwards over the suit
    ring = map_range(tree, math_node(tree, 'FRACT', math_node(
        tree, 'MULTIPLY_ADD', distance, 1.4,
        math_node(tree, 'MULTIPLY', seconds, -1.1))),
        0.84, 1.0, 0.0, 1.0, 'SMOOTHSTEP')
    landing = math_node(tree, 'SUBTRACT', 1.0, grown)
    return grown, out_of_reach, ring, landing


def wing_cells(tree, membrane, grown, out_of_reach, ring, landing):
    """Hexagons of the lattice over a wing's membrane, as big as grown."""
    points = hexagon_cells(tree, membrane)
    points = node(tree, "GeometryNodeDeleteGeometry",
                  [("Geometry", points),
                   ("Selection", out_of_reach)]).outputs[0]
    for attribute, value in (("ring", ring), ("landing", landing)):
        points = node(tree, "GeometryNodeStoreNamedAttribute",
                      [("Geometry", points), ("Name", attribute),
                       ("Value", value)], data_type='FLOAT').outputs[0]
    hexagon = node(tree, "GeometryNodeMeshCircle",
                   [("Vertices", 6),
                    ("Radius", PLATE_PITCH / math.sqrt(3))],
                   fill_type='NGON')
    hexagon = node(tree, "GeometryNodeTransform",
                   [("Geometry", hexagon.outputs[0]),
                    ("Rotation", (0.0, 0.0, math.radians(30)))])
    up = node(tree, "GeometryNodeInputNamedAttribute", [("Name", "up")],
              data_type='FLOAT_VECTOR').outputs["Attribute"]
    tilt = node(tree, "FunctionNodeAlignRotationToVector",
                [("Vector", up)], axis='Z')
    size = math_node(tree, 'MULTIPLY', grown, PLATE_GAP)
    plates = node(tree, "GeometryNodeInstanceOnPoints",
                  [("Points", points), ("Instance", hexagon.outputs[0]),
                   ("Rotation", tilt.outputs[0]),
                   ("Scale", node(tree, "ShaderNodeCombineXYZ",
                                  [("X", size), ("Y", size),
                                   ("Z", size)]).outputs[0])])
    return node(tree, "GeometryNodeRealizeInstances",
                [("Geometry", plates.outputs[0])]).outputs[0]


def dual_cells(tree, membrane, grown, out_of_reach, ring, landing):
    """The cells of the membrane's dual mesh, as big as grown."""
    cells = node(tree, "GeometryNodeDualMesh", [("Mesh", membrane)])
    cells = node(tree, "GeometryNodeSplitEdges",
                 [("Mesh", cells.outputs[0])]).outputs[0]
    cells = node(tree, "GeometryNodeDeleteGeometry",
                 [("Geometry", cells), ("Selection", out_of_reach)],
                 domain='FACE').outputs[0]
    cells = node(tree, "GeometryNodeScaleElements",
                 [("Geometry", cells),
                  ("Scale", math_node(tree, 'MULTIPLY', grown,
                                      PLATE_GAP))],
                 domain='FACE').outputs[0]
    for attribute, value in (("ring", ring), ("landing", landing)):
        cells = node(tree, "GeometryNodeStoreNamedAttribute",
                     [("Geometry", cells), ("Name", attribute),
                      ("Value", value)],
                     data_type='FLOAT', domain='FACE').outputs[0]
    return cells


def extruded_plates(tree, cells, grown, plate, seam):
    """Plates of the cells that fly in along the normal and straddle the
    membrane once landed, in the plate material with seam sides."""
    thickness = math_node(tree, 'MULTIPLY', grown, PLATE_THICKNESS)
    lift = math_node(tree, 'SUBTRACT',
                     map_range(tree, grown, 0.0, 1.0, 0.25, 0.0),
                     math_node(tree, 'MULTIPLY', thickness, 0.5))
    normal = node(tree, "GeometryNodeInputNormal").outputs[0]
    lifted = node(tree, "ShaderNodeVectorMath", [(0, normal), ("Scale", lift)],
                  operation='SCALE').outputs[0]
    cells = node(tree, "GeometryNodeSetPosition",
                 [("Geometry", cells), ("Offset", lifted)]).outputs[0]

    plates = node(tree, "GeometryNodeExtrudeMesh",
                  [("Mesh", cells), ("Offset Scale", thickness)],
                  mode='FACES')
    armored = node(tree, "GeometryNodeSetMaterial",
                   [("Geometry", plates.outputs["Mesh"]), ("Material", plate)])
    return node(tree, "GeometryNodeSetMaterial",
                [("Geometry", armored.outputs[0]),
                 ("Selection", plates.outputs["Side"]),
                 ("Material", seam)]).outputs[0]


def nano_group(name, plate, seam, wing):
    """Geometry Nodes: armor plates over the faces of material 0 that grow
    out of the object's origin and fall back, once every SECONDS. A wing is
    covered by a hexagonal lattice, anything else by the cells of its dual
    mesh."""
    tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out='INPUT',
                              socket_type='NodeSocketGeometry')
    tree.interface.new_socket("Geometry", in_out='OUTPUT',
                              socket_type='NodeSocketGeometry')
    group_input = tree.nodes.new("NodeGroupInput").outputs[0]
    group_output = tree.nodes.new("NodeGroupOutput").inputs[0]

    grown, out_of_reach, ring, landing = suit_reach(tree)
    index = node(tree, "GeometryNodeInputMaterialIndex").outputs[0]
    membrane = node(tree, "GeometryNodeDeleteGeometry",
                    [("Geometry", group_input),
                     ("Selection", math_node(tree, 'GREATER_THAN', index,
                                             0.5))],
                    domain='FACE').outputs[0]
    cells = (wing_cells if wing else dual_cells)(
        tree, membrane, grown, out_of_reach, ring, landing)
    armored = extruded_plates(tree, cells, grown, plate, seam)

    joined = node(tree, "GeometryNodeJoinGeometry")
    tree.links.new(armored, joined.inputs[0])
    tree.links.new(group_input, joined.inputs[0])
    tree.links.new(joined.outputs[0], group_output)
    return tree


def nano_armor(butterfly):
    scene = bpy.context.scene
    scene.eevee.use_raytracing = True
    scene.eevee.ray_tracing_options.resolution_scale = '1'

    plate = plate_material()
    seam = emission_material("Nano Seam", color("#00f0ff"), 2.5)
    wing_armor = nano_group("Nano Wing Armor", plate, seam, True)
    body_armor = nano_group("Nano Body Armor", plate, seam, False)
    for part in butterfly.children:
        if part.type == 'MESH' and part.name != "Antennae":
            modifier = part.modifiers.new("Nano Armor", 'NODES')
            modifier.node_group = (wing_armor if "Wing" in part.name
                                   else body_armor)


def butterfly02():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    butterfly, wings = add_butterfly()
    nano_armor(butterfly)
    camera = add_camera()
    animate(butterfly, wings, camera)
    scene.frame_set(1)
