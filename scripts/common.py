import importlib
import os
import sys

scripts_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(scripts_dir)

PREVIEW = os.environ.get("PREVIEW", "") not in ("", "0")
PREVIEW_PERCENTAGE = 50
PREVIEW_STEP = 4


def set_preview(scene):
    """Render at half resolution and every fourth frame. The frame rate drops
    with the frames, so a video lasts as long as the whole one."""
    scene.render.resolution_percentage = PREVIEW_PERCENTAGE
    scene.frame_step = PREVIEW_STEP
    scene.render.fps_base *= PREVIEW_STEP


def load_project(target):
    """Build the scene of the project passed after "--" and return the output
    path (without extension) inside the root-level target directory.

    A project scripts/<theme>-<name>/ must provide <name>.py with a <name>()
    function, e.g. scripts/cyberpunk-butterfly00/butterfly00.py:butterfly00().
    It may import the modules of other projects, as the cyberpunk-butterfly
    variants do from butterfly00.

    With PREVIEW=1 in the environment the scene is set up for a preview (see
    set_preview()), and the output path is in the preview folder of target.
    """
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not args:
        sys.exit("usage: blender -b -P <script> -- <project>")

    project = args[0]
    project_dir = os.path.join(scripts_dir, project)
    if not os.path.isdir(project_dir):
        sys.exit(f"project not found: {project_dir}")

    name = project.rsplit("-", 1)[-1]
    sys.path.insert(0, project_dir)
    # the other projects come last, so a project can import their modules,
    # e.g. "from butterfly00 import node" (project.sh new keeps names unique)
    sys.path += sorted(os.path.join(scripts_dir, folder)
                       for folder in os.listdir(scripts_dir)
                       if "-" in folder and folder != project
                       and os.path.isdir(os.path.join(scripts_dir, folder)))
    getattr(importlib.import_module(name), name)()

    if PREVIEW:
        import bpy  # the rest of this file works outside Blender
        set_preview(bpy.context.scene)
        target = os.path.join(target, "preview")

    target_dir = os.path.join(root_dir, target)
    os.makedirs(target_dir, exist_ok=True)

    return os.path.join(target_dir, project)
