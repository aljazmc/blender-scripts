"""Run by tests/draft/blender before the exporter in $DRAFT_EXPORTER: after a
project is built, its scene is cut to 10% resolution and $FRAMES frames
(default 2). dv stays at 100%, and png keeps all frames, as it renders the
middle one of the whole animation."""
import importlib
import os
import sys

import bpy

sys.dont_write_bytecode = True
EXPORTER = os.environ["DRAFT_EXPORTER"]
sys.path.insert(0, os.path.abspath(os.path.dirname(EXPORTER)))
common = importlib.import_module("common")
build = common.load_project


def load_project(target):
    output = build(target)
    scene = bpy.context.scene
    scene.render.resolution_percentage = (100 if EXPORTER.endswith("exportdv.py")
                                          else 10)
    if EXPORTER.endswith("exportpng.py"):
        return output  # its frame is the middle of the whole animation
    scene.frame_end = min(scene.frame_end, scene.frame_start
                          + int(os.environ.get("FRAMES", "2")) - 1)
    return output


common.load_project = load_project
