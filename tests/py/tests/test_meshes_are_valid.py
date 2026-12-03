"""Every project has meshes, and each has faces, finite coordinates and
passes mesh.validate().

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_meshes_are_valid.py
"""
import unittest

import blender
import probe_scene


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class MeshesAreValidTest(unittest.TestCase):

    def test_meshes_are_valid(self):
        for project in blender.projects():
            with self.subTest(project=project):
                scene = probe_scene.result(project)
                self.assertTrue(scene["meshes"], "no meshes")
                for mesh in scene["meshes"]:
                    self.assertGreater(mesh["faces"], 0, f"{mesh['name']} has no faces")
                    self.assertEqual(mesh["not_finite"], 0, f"{mesh['name']} has NaN or inf coordinates")
                    self.assertFalse(mesh["invalid"], f"{mesh['name']} fails mesh.validate()")

