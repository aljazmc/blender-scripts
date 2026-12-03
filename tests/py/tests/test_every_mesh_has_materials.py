"""Every mesh has a material in each of its slots: a mesh without one
renders flat grey, and exports without one.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_every_mesh_has_materials.py
"""
import unittest

import blender
import probe_scene


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class EveryMeshHasMaterialsTest(unittest.TestCase):

    def test_every_mesh_has_materials(self):
        # a mesh without a material renders flat grey, and exports without one
        for project in blender.projects():
            with self.subTest(project=project):
                scene = probe_scene.result(project)
                for mesh in scene["meshes"]:
                    self.assertGreater(mesh["slots"], 0, f"{mesh['name']} has no material")
                    self.assertEqual(mesh["empty_slots"], 0, f"{mesh['name']} has empty material slots")

