"""What the test_* files about the scene check: every project built in
Blender, its scene measured inside it (see blender.py), once per test run."""
import blender

PROBE = '''
import hashlib
camera = scene.camera
result = {
    "camera": camera.type if camera else None,
    "engine": scene.render.engine,
    "fps": scene.render.fps / scene.render.fps_base,
    "frames": [scene.frame_start, scene.frame_end],
    "resolution": [scene.render.resolution_x, scene.render.resolution_y,
                   scene.render.resolution_percentage],
    "meshes": [],
    "materials": {},
    "world": None,
    "missing_files": [],
    "outside_scene": [o.name for o in bpy.data.objects if o.name not in scene.objects],
}


def reaches_output(tree, output_type):
    outputs = [n for n in tree.nodes if n.bl_idname == output_type]
    active = [n for n in outputs if getattr(n, "is_active_output", True)] or outputs
    return any(n.inputs["Surface"].is_linked for n in active)


fingerprint = hashlib.sha256()
for owner, curves in sorted(fcurves().items()):
    for curve in curves:
        keys = [0.0] * (len(curve.keyframe_points) * 2)
        curve.keyframe_points.foreach_get("co", keys)
        fingerprint.update(f"{owner} {curve.data_path} {curve.array_index} {round(sum(keys), 3)}".encode())
for obj in sorted(scene.objects, key=lambda o: o.name):
    fingerprint.update(f"{obj.name} {obj.type} {tuple(round(v, 4) for v in obj.matrix_world.translation)}".encode())
    if obj.type != "MESH":
        continue
    mesh = obj.data
    coordinates = [0.0] * (len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", coordinates)
    fingerprint.update(f"{len(mesh.vertices)} {round(sum(coordinates), 3)}".encode())
    check = mesh.copy()
    fixed = check.validate(verbose=False)
    bpy.data.meshes.remove(check)
    slots = [slot.material for slot in obj.material_slots]
    result["meshes"].append({
        "name": obj.name,
        "faces": len(mesh.polygons),
        "not_finite": sum(1 for v in coordinates if not math.isfinite(v)),
        "invalid": fixed,
        "slots": len(slots),
        "empty_slots": sum(1 for m in slots if m is None),
    })
    for material in slots:
        if material and material.name not in result["materials"]:
            result["materials"][material.name] = bool(
                material.use_nodes and material.node_tree
                and reaches_output(material.node_tree, "ShaderNodeOutputMaterial"))

world = scene.world
if world:
    result["world"] = bool(world.use_nodes and world.node_tree
                           and reaches_output(world.node_tree, "ShaderNodeOutputWorld"))

for image in bpy.data.images:
    if image.source in ("FILE", "SEQUENCE", "MOVIE") and not image.packed_file:
        if not os.path.exists(bpy.path.abspath(image.filepath)):
            result["missing_files"].append(f"{image.name}: {image.filepath}")

result["fingerprint"] = fingerprint.hexdigest()
emit(result)
'''


def result(project):
    """The measurements of the project's scene, shared by the tests."""
    return blender.probed(project, PROBE)


def build(project):
    """The measurements of another build of the project, not shared."""
    return blender.probe(project, PROBE)
