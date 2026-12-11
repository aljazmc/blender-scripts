import os
import runpy
import sys

import addon_utils
import bpy
from bpy_extras import io_utils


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


def restore_settings():
    """Reload the FBX add-on with its settings. Blender 5.0 on Python 3.14,
    as in Ubuntu 26.04, loses them: its orientation_helper() replaces the
    annotations of a class, which Python 3.14 no longer keeps in __dict__."""
    original = io_utils.orientation_helper

    def orientation_helper(**axes):
        def wrapper(cls):
            settings = dict(cls.__annotations__)
            cls = original(**axes)(cls)
            cls.__annotations__ = {**settings, **cls.__annotations__}
            return cls
        return wrapper

    addon_utils.disable("io_scene_fbx")
    for name in [n for n in sys.modules if n.split(".")[0] == "io_scene_fbx"]:
        del sys.modules[name]
    io_utils.orientation_helper = orientation_helper
    try:
        addon_utils.enable("io_scene_fbx")
    finally:
        io_utils.orientation_helper = original


if "bake_anim" not in bpy.ops.export_scene.fbx.get_rna_type().properties:
    restore_settings()

output = runpy.run_path(project_script())["load_project"]("build")

bpy.ops.export_scene.fbx(
    filepath=output + ".fbx",
    bake_anim=True
)
