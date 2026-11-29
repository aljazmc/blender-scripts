import os
import subprocess
import sys
import tempfile

import bpy

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common import load_project

output = load_project("build")

scene = bpy.context.scene

scene.frame_set(100)
scene.render.image_settings.media_type = 'IMAGE'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

# Blender on Alpine can't write WebP, so FFmpeg encodes a PNG
with tempfile.TemporaryDirectory() as tmp:
    png = os.path.join(tmp, "frame.png")
    scene.render.filepath = png
    bpy.ops.render.render(write_still=True)

    subprocess.run([
        "ffmpeg", "-v", "error", "-y",
        "-i", png,
        "-c:v", "libwebp", "-pix_fmt", "bgra", "-quality", "90",
        output + ".webp"
    ], check=True)
