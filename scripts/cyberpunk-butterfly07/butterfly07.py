"""cyberpunk-butterfly07: wings that dissolve into voxels and rebuild.

The scene, colors and flight of cyberpunk-butterfly00, but twice a loop the
wings break up from the tips into glowing cubes that tumble away in the
slipstream, then fly back together. Shows off:
- Geometry Nodes instancing: points scattered over the wings, snapped to a
  voxel grid and merged so every cell holds one cube;
- attributes carried from the mesh to its instances: every cube takes the
  wing's UV coordinates where it came from, so the wing's own material
  paints it, gradient and spots included;
- motion that is a pure function of Scene Time: a dissolve front sweeping
  over the wing, whose distance drives where every cube flies, how it
  tumbles and when it vanishes; reversing the front reassembles the wing.
"""

import math

import bpy

from butterfly00 import (
    add_butterfly, add_camera, add_world, animate, clear_scene, map_range,
    math_node, node, setup_scene,
)


# --- voxels ----------------------------------------------------------------

VOXEL = 0.045  # meters per voxel cell
SCATTER = 0.9  # meters past the front where a cube is gone


def vector(tree, x=0.0, y=0.0, z=0.0):
    return node(tree, "ShaderNodeCombineXYZ",
                [("X", x), ("Y", y), ("Z", z)]).outputs[0]


def vector_math(tree, operation, a, b=None, scale=None):
    inputs = [(0, a)]
    if b is not None:
        inputs.append((1, b))
    if scale is not None:
        inputs.append(("Scale", scale))
    return node(tree, "ShaderNodeVectorMath", inputs,
                operation=operation).outputs[0]


def dissolve_front(tree):
    """The front that sweeps over the wing: at the tips at 0 s, near the
    root at 2.5 s, out at 5 s. Returns the position field and how far a
    point is past the front."""
    seconds = node(tree, "GeometryNodeInputSceneTime").outputs["Seconds"]
    front = math_node(tree, 'MULTIPLY_ADD', math_node(
        tree, 'COSINE', math_node(tree, 'MULTIPLY', seconds,
                                  2 * math.pi / 5)), 0.95, 1.18)
    position = node(tree, "GeometryNodeInputPosition").outputs[0]
    distance = node(tree, "ShaderNodeVectorMath", [(0, position)],
                    operation='LENGTH').outputs["Value"]
    return position, math_node(tree, 'SUBTRACT', distance, front)


def burning_wing(tree, geometry, past):
    """What is left of the wing, with a burning edge along the front."""
    wing = node(tree, "GeometryNodeDeleteGeometry",
                [("Geometry", geometry),
                 ("Selection", math_node(tree, 'GREATER_THAN', past, 0.0))],
                domain='FACE').outputs[0]
    return node(tree, "GeometryNodeSetMaterialIndex",
                [("Geometry", wing),
                 ("Selection", math_node(tree, 'GREATER_THAN', past, -0.05)),
                 ("Material Index", 1)]).outputs[0]


def voxel_points(tree, geometry, position, past):
    """One point per voxel cell over the membrane that the front has
    passed, holding the cell's UV and how far past the front it was. The
    distance is stored, as the cubes leave the place it was measured at:
    returns the points and the stored distance."""
    index = node(tree, "GeometryNodeInputMaterialIndex").outputs[0]
    points = node(tree, "GeometryNodeDistributePointsOnFaces",
                  [("Mesh", geometry),
                   ("Selection", math_node(tree, 'LESS_THAN', index, 0.5)),
                   ("Density", 1.6 / VOXEL ** 2), ("Seed", 7)])
    uv = node(tree, "GeometryNodeInputNamedAttribute", [("Name", "UVMap")],
              data_type='FLOAT_VECTOR').outputs["Attribute"]
    points = node(tree, "GeometryNodeStoreNamedAttribute",
                  [("Geometry", points.outputs["Points"]),
                   ("Name", "voxel_uv"), ("Value", uv)],
                  data_type='FLOAT_VECTOR')
    snapped = node(tree, "ShaderNodeVectorMath",
                   [(0, position), (1, (VOXEL, VOXEL, VOXEL))],
                   operation='SNAP').outputs[0]
    points = node(tree, "GeometryNodeSetPosition",
                  [("Geometry", points.outputs[0]),
                   ("Position", snapped)])
    points = node(tree, "GeometryNodeMergeByDistance",
                  [("Geometry", points.outputs[0]),
                   ("Distance", VOXEL * 0.5)]).outputs[0]
    points = node(tree, "GeometryNodeDeleteGeometry",
                  [("Geometry", points),
                   ("Selection", node(tree, "FunctionNodeBooleanMath", [
                       (0, math_node(tree, 'LESS_THAN', past, 0.0)),
                       (1, math_node(tree, 'GREATER_THAN', past, SCATTER))],
                       operation='OR').outputs[0])]).outputs[0]
    points = node(tree, "GeometryNodeStoreNamedAttribute",
                  [("Geometry", points), ("Name", "past"), ("Value", past)],
                  data_type='FLOAT').outputs[0]
    past = node(tree, "GeometryNodeInputNamedAttribute", [("Name", "past")],
                data_type='FLOAT').outputs["Attribute"]
    return points, past


def flying_cubes(tree, points, past):
    """A cube on every point that flies off its own way, swept back and up,
    tumbles and shrinks the further it is past the front."""
    cell = node(tree, "GeometryNodeInputIndex").outputs[0]
    own = node(tree, "FunctionNodeRandomValue",
               [("Min", (-0.7, -0.5, -0.4)), ("Max", (0.7, 0.3, 0.8)),
                ("ID", cell), ("Seed", 3)], data_type='FLOAT_VECTOR')
    away = vector_math(tree, 'ADD', own.outputs[0], (0.0, -1.3, 0.35))
    travel = math_node(tree, 'POWER', past, 1.4)
    points = node(tree, "GeometryNodeSetPosition",
                  [("Geometry", points),
                   ("Offset", vector_math(tree, 'SCALE', away,
                                          scale=travel))]).outputs[0]

    spin = node(tree, "FunctionNodeRandomValue",
                [("Min", (-6.0, -6.0, -6.0)), ("Max", (6.0, 6.0, 6.0)),
                 ("ID", cell), ("Seed", 5)], data_type='FLOAT_VECTOR')
    tumble = node(tree, "FunctionNodeEulerToRotation",
                  [("Euler", vector_math(tree, 'SCALE', spin.outputs[0],
                                         scale=past))])
    size = map_range(tree, past, 0.0, SCATTER, 1.0, 0.0)
    size = math_node(tree, 'POWER', size, 0.5)
    cube = node(tree, "GeometryNodeMeshCube",
                [("Size", (VOXEL * 0.85,) * 3)])
    cubes = node(tree, "GeometryNodeInstanceOnPoints",
                 [("Points", points), ("Instance", cube.outputs["Mesh"]),
                  ("Rotation", tumble.outputs[0]),
                  ("Scale", vector(tree, size, size, size))])
    return node(tree, "GeometryNodeRealizeInstances",
                [("Geometry", cubes.outputs[0])]).outputs[0]


def painted_cubes(tree, cubes, past, paint, glow):
    """The wing's own material paints a cube by the UV it came from; the
    cubes still near the front glow."""
    voxel_uv = node(tree, "GeometryNodeInputNamedAttribute",
                    [("Name", "voxel_uv")], data_type='FLOAT_VECTOR')
    cubes = node(tree, "GeometryNodeStoreNamedAttribute",
                 [("Geometry", cubes), ("Name", "UVMap"),
                  ("Value", voxel_uv.outputs["Attribute"])],
                 data_type='FLOAT2', domain='CORNER').outputs[0]
    cubes = node(tree, "GeometryNodeSetMaterial",
                 [("Geometry", cubes), ("Material", paint)]).outputs[0]
    return node(tree, "GeometryNodeSetMaterial",
                [("Geometry", cubes),
                 ("Selection", math_node(tree, 'LESS_THAN', past, 0.12)),
                 ("Material", glow)]).outputs[0]


def voxel_group(paint, glow):
    """Geometry Nodes: the wing (membrane 0, rim 1) is cut off past a front
    that sweeps in from the tips and out again; past the front it is a
    cloud of cubes in the paint material, glowing ones at the front."""
    tree = bpy.data.node_groups.new("Voxel Dissolve", "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out='INPUT',
                              socket_type='NodeSocketGeometry')
    tree.interface.new_socket("Geometry", in_out='OUTPUT',
                              socket_type='NodeSocketGeometry')
    group_input = tree.nodes.new("NodeGroupInput").outputs[0]
    group_output = tree.nodes.new("NodeGroupOutput").inputs[0]

    position, past = dissolve_front(tree)
    wing = burning_wing(tree, group_input, past)
    points, past = voxel_points(tree, group_input, position, past)
    cubes = flying_cubes(tree, points, past)
    cubes = painted_cubes(tree, cubes, past, paint, glow)

    joined = node(tree, "GeometryNodeJoinGeometry")
    tree.links.new(cubes, joined.inputs[0])
    tree.links.new(wing, joined.inputs[0])
    tree.links.new(joined.outputs[0], group_output)
    return tree


def voxels(butterfly):
    dissolve = voxel_group(bpy.data.materials["Wing"],
                           bpy.data.materials["Wing Rim"])
    for part in butterfly.children:
        if "Wing" in part.name:
            part.modifiers.new("Voxel Dissolve", 'NODES').node_group = dissolve


def butterfly07():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    butterfly, wings = add_butterfly()
    voxels(butterfly)
    camera = add_camera()
    animate(butterfly, wings, camera)
    scene.frame_set(1)
