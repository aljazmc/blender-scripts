"""Every project renders through a camera, with EEVEE.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_renders_through_a_camera_with_eevee.py
"""
import unittest

import blender
import probe_scene


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class RendersThroughACameraWithEeveeTest(unittest.TestCase):

    def test_renders_through_a_camera_with_eevee(self):
        for project in blender.projects():
            with self.subTest(project=project):
                scene = probe_scene.result(project)
                self.assertEqual(scene["camera"], "CAMERA", "scene.camera must be a camera")
                self.assertIn("EEVEE", scene["engine"])

