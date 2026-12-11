import os
import runpy
import subprocess
import sys
import tempfile

import bpy


def project_script():
    """The script of the project passed after "--", which builds its scene:
    scripts/<theme>-<name>/<name>.py."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not args:
        sys.exit("usage: blender -b -P <script> -- <project>")
    project = args[0]
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), project,
                          project.rsplit("-", 1)[-1] + ".py")
    if not os.path.isfile(script):
        sys.exit(f"project not found: {os.path.dirname(script)}")
    return script


output = runpy.run_path(project_script())["load_project"]("build")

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
