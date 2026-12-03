"""No project uses an image file that is missing: it would render magenta.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_no_missing_files.py
"""
import unittest

import blender
import probe_scene


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class NoMissingFilesTest(unittest.TestCase):

    def test_no_missing_files(self):
        # a missing image renders magenta
        for project in blender.projects():
            with self.subTest(project=project):
                scene = probe_scene.result(project)
                self.assertEqual(scene["missing_files"], [])

