"""What the test_* files about the animation check: every project built in
Blender and stepped through every frame (see blender.py), once per test run.
A still scene, with nothing animated, passes them.
"""
import blender

PROBE = '''
camera = scene.camera
keys = {}
for owner, curves in fcurves().items():
    times = [k.co[0] for c in curves for k in c.keyframe_points]
    if times:
        keys[owner] = [min(times), max(times)]

moving = [o for o in scene.objects if o.animation_data and o.animation_data.action]
paths = {o.name: [] for o in moving}
views = {o.name: [] for o in subjects()}
for frame in range(scene.frame_start, scene.frame_end + 1):
    scene.frame_set(frame)
    for obj in moving:
        m = obj.matrix_world
        paths[obj.name].append(list(m.translation) + list(m.to_quaternion()))
    for obj in subjects():
        points = corners(obj)
        if not points:
            points = [obj.matrix_world.translation]
        centre = sum(points, Vector()) / len(points)
        c = world_to_camera_view(scene, camera, centre)
        projected = [world_to_camera_view(scene, camera, p) for p in points]
        views[obj.name].append({
            "frame": frame, "x": c.x, "y": c.y, "depth": c.z,
            "width": max(p.x for p in projected) - min(p.x for p in projected),
            "height": max(p.y for p in projected) - min(p.y for p in projected),
        })
emit({
    "frames": [scene.frame_start, scene.frame_end],
    "camera": camera.name,
    "clip": [camera.data.clip_start, camera.data.clip_end],
    "keys": keys,
    "paths": paths,
    "views": views,
})
'''


def steps(path):
    """(distance, degrees) moved between consecutive frames of a path of
    [x, y, z, qw, qx, qy, qz]."""
    import itertools
    import math
    out = []
    for a, b in itertools.pairwise(path):
        distance = math.dist(a[:3], b[:3])
        dot = abs(sum(p * q for p, q in zip(a[3:], b[3:])))
        degrees = math.degrees(2 * math.acos(min(1.0, dot)))
        out.append((distance, degrees))
    return out


def result(project):
    """The measurements of the project's animation, shared by the tests."""
    return blender.probed(project, PROBE)
