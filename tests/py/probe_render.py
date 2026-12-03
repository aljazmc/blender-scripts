"""What the test_* files about the renders check: every project built in
Blender and small test renders of frames across its animation measured (see
blender.py), once per test run. Renders at 160x90 with few samples, about a
second a frame.
"""
import blender

WIDTH, HEIGHT, SAMPLES = 160, 90, 4
# the renders the checks below sample, across the animation
POINTS = (0.0, 0.25, 0.5, 0.75, 1.0)

PROBE = f'''
import numpy as np
render = scene.render
render.resolution_x, render.resolution_y = {WIDTH}, {HEIGHT}
render.resolution_percentage = 100
render.image_settings.file_format = "PNG"
render.image_settings.color_mode = "RGB"
if hasattr(scene, "eevee"):
    scene.eevee.taa_render_samples = {SAMPLES}


def shoot(frame, name):
    scene.frame_set(frame)
    render.filepath = os.path.join(TMP, name + ".png")
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(render.filepath)
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    rgb = pixels.reshape(-1, 4)[:, :3]
    # Rec. 709 luminance of the stored, display-referred values
    return rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32), rgb


start, end = scene.frame_start, scene.frame_end
frames = sorted({{round(start + p * (end - start)) for p in {POINTS!r}}})
shots = {{}}
result = {{"frames": []}}
for frame in frames:
    luminance, rgb = shoot(frame, f"frame{{frame}}")
    shots[frame] = luminance
    result["frames"].append({{
        "frame": frame,
        "finite": bool(np.isfinite(rgb).all()),
        "mean": float(luminance.mean()),
        "std": float(luminance.std()),
        "clipped": float((rgb.min(axis=1) >= 0.999).mean()),
    }})
result["changes"] = [float(np.abs(shots[a] - shots[b]).mean())
                     for a, b in zip(frames, frames[1:])]

middle = frames[len(frames) // 2]
hidden = []
for obj in subjects():
    for part in [obj] + list(obj.children_recursive):
        if not part.hide_render:
            part.hide_render = True
            hidden.append(part.name)
if hidden:
    without, _ = shoot(middle, "without")
    result["subject"] = {{"names": [o.name for o in subjects()],
                          "change": float(np.abs(shots[middle] - without).mean())}}
emit(result)
'''


def result(project):
    """The measurements of the project's test renders, shared by the tests."""
    return blender.probed(project, PROBE)
