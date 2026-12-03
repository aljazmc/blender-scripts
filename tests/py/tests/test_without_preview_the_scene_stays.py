"""Without PREVIEW, load_project() of scripts/common.py leaves the scene as
the project built it.

Run: python3 -m unittest discover tests/py -p test_without_preview_the_scene_stays.py
"""
import unittest

from load_common import load


class WithoutPreviewTheSceneStaysTest(unittest.TestCase):

    def test_without_preview_the_scene_stays(self):
        output, scene = load(False)
        self.assertEqual(output, "build/test-nothing00")
        self.assertEqual(scene.render.resolution_percentage, 100)
        self.assertEqual(scene.frame_step, 1)
        self.assertEqual(scene.render.fps_base, 1)

