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

render = bpy.context.scene.render

render.image_settings.media_type = 'IMAGE'
render.image_settings.file_format = 'PNG'
render.image_settings.color_mode = 'RGB'

render.resolution_x = 640
render.resolution_y = 360

with tempfile.TemporaryDirectory() as frames_dir:
    render.filepath = os.path.join(frames_dir, "")
    bpy.ops.render.render(animation=True)

    subprocess.run([
        "ffmpeg", "-y",
        "-framerate", str(render.fps / render.fps_base),
        # a glob, as a preview leaves gaps in the numbers
        "-pattern_type", "glob", "-i", os.path.join(frames_dir, "*.png"),
        "-vf", "split[a][b];[a]palettegen[p];[b][p]paletteuse",
        "-loop", "0",
        output + ".gif"
    ], check=True)
