"""Every material and the world reach their Surface outputs: an
unconnected output renders black.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_shaders_reach_their_outputs.py
"""
import unittest

import blender
import probe_scene


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class ShadersReachTheirOutputsTest(unittest.TestCase):

    def test_shaders_reach_their_outputs(self):
        # an unconnected Material Output renders black
        for project in blender.projects():
            with self.subTest(project=project):
                scene = probe_scene.result(project)
                broken = [name for name, ok in scene["materials"].items() if not ok]
                self.assertEqual(broken, [], "materials whose Surface output isn't connected")
                self.assertIsNotNone(scene["world"], "the scene has no world")
                self.assertTrue(scene["world"], "the world's Surface output isn't connected")

