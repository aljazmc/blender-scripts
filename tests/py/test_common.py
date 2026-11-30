"""Tests for scripts/common.py, which needs no bpy until a project is built.
Run: python3 -m unittest discover tests/py"""
import importlib
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
common = importlib.import_module("common")


class LoadProjectTest(unittest.TestCase):

    def test_exits_with_a_message_on_a_bad_project(self):
        cases = {
            "no arguments": (["blender", "-b", "-P", "exportpng.py"],
                             "usage: blender -b -P <script> -- <project>"),
            "no project": (["blender", "-b", "-P", "exportpng.py", "--"],
                           "usage: blender -b -P <script> -- <project>"),
            "unknown project": (["blender", "--", "no-such-project"],
                                "project not found: "),
        }
        for case, (argv, message) in cases.items():
            with self.subTest(case), mock.patch.object(sys, "argv", argv):
                with self.assertRaises(SystemExit) as raised:
                    common.load_project("build")
                self.assertIn(message, str(raised.exception.code))


class PreviewTest(unittest.TestCase):

    def load(self, preview):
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

    def test_is_smaller_and_shorter_but_lasts_as_long(self):
        output, scene = self.load(True)
        self.assertEqual(output, "build/preview/test-nothing00")
        self.assertEqual(scene.render.resolution_percentage, 50)
        self.assertEqual(scene.frame_step, 4)
        # a quarter of the frames at a quarter of the rate
        self.assertEqual(scene.render.fps / scene.render.fps_base, 7.5)

    def test_without_it_the_scene_stays(self):
        output, scene = self.load(False)
        self.assertEqual(output, "build/test-nothing00")
        self.assertEqual(scene.render.resolution_percentage, 100)
        self.assertEqual(scene.frame_step, 1)
        self.assertEqual(scene.render.fps_base, 1)


if __name__ == "__main__":
    unittest.main()
