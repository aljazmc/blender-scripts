"""A second build of every project gives the same scene.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_builds_the_same_scene_every_time.py
"""
import unittest

import blender
import probe_scene


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class BuildsTheSameSceneEveryTimeTest(unittest.TestCase):

    def test_builds_the_same_scene_every_time(self):
        for project in blender.projects():
            with self.subTest(project=project):
                scene = probe_scene.result(project)
                again = probe_scene.build(project)
                self.assertEqual(again["fingerprint"], scene["fingerprint"],
                                 "a second build gave another scene")

