"""scripts/common.py, imported for the test_* files about it, which need no
bpy until a project is built."""
import importlib
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
common = importlib.import_module("common")


def load(preview):
    """What load_project("build") returns, and the scene it leaves, for a
    project that does nothing, with a stand-in for bpy."""
    render = SimpleNamespace(resolution_percentage=100, fps=30, fps_base=1.0)
    scene = SimpleNamespace(render=render, frame_step=1)
    bpy = SimpleNamespace(context=SimpleNamespace(scene=scene))
    project = SimpleNamespace(nothing00=lambda: None)
    with tempfile.TemporaryDirectory() as root:
        scripts = Path(root, "scripts")
        (scripts / "test-nothing00").mkdir(parents=True)
        with mock.patch.multiple(common, scripts_dir=str(scripts), root_dir=root, PREVIEW=preview), \
                mock.patch.dict(sys.modules, bpy=bpy, nothing00=project), \
                mock.patch.object(sys, "path", list(sys.path)), \
                mock.patch.object(sys, "argv", ["blender", "--", "test-nothing00"]):
            output = common.load_project("build")
        return Path(output).relative_to(root).as_posix(), scene
