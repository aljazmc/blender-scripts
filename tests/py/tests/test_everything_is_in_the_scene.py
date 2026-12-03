"""Every object is in the scene: the others are neither rendered nor
exported.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_everything_is_in_the_scene.py
"""
import unittest

import blender
import probe_scene


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class EverythingIsInTheSceneTest(unittest.TestCase):

    def test_everything_is_in_the_scene(self):
        # objects outside the scene are neither rendered nor exported
        for project in blender.projects():
            with self.subTest(project=project):
                scene = probe_scene.result(project)
                self.assertEqual(scene["outside_scene"], [])

