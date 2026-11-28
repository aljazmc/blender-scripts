import os
import sys

import addon_utils
import bpy
from bpy_extras import io_utils

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common import load_project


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

output = load_project("build")

bpy.ops.export_scene.fbx(
    filepath=output + ".fbx",
    bake_anim=True
)
