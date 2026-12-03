import os
import sys

import bpy

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common import load_project
from gltf_ready import prepare

output = load_project("build")
prepare(bpy.context.scene)

bpy.ops.export_scene.gltf(
    filepath=output + ".gltf",
    export_format="GLTF_SEPARATE",
    use_active_collection=True,
    export_cameras=True,
    export_bake_animation=True,
    export_animation_mode="SCENE",
    export_anim_scene_split_object=False,  # one animation, as viewers play one
    export_extras=True,  # the view of the 3D gallery
    export_apply=True
)
