import os
import runpy
import sys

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
render.filepath = output + ".dv"

render.image_settings.media_type = 'VIDEO'
render.ffmpeg.format = 'DV'
render.ffmpeg.codec = 'DV'

render.resolution_x = 720
render.resolution_y = 576
render.fps = 25
render.fps_base = 1

bpy.ops.render.render(animation=True)
