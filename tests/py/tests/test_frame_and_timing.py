"""Every project renders 1920x1080 at 100%, from frame 0 or later, at a
common frame rate.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_frame_and_timing.py
"""
import unittest

import blender
import probe_scene


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class FrameAndTimingTest(unittest.TestCase):

    def test_frame_and_timing(self):
        for project in blender.projects():
            with self.subTest(project=project):
                scene = probe_scene.result(project)
                self.assertEqual(scene["resolution"], [1920, 1080, 100])
                start, end = scene["frames"]
                self.assertGreaterEqual(start, 0)
                self.assertGreaterEqual(end, start)
                self.assertIn(scene["fps"], (24, 25, 30, 50, 60))

