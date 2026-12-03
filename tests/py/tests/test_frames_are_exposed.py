"""Test renders across the animation are neither black nor washed out, and
few of their pixels are blown out.

Renders at 160x90 with few samples, about a second a frame.
Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_frames_are_exposed.py
"""
import unittest

import blender
import probe_render

# mean luminance (0..1) of a frame: below is black, above is washed out
DARK, BRIGHT = 0.02, 0.85
# share of pixels at or above full white that counts as blown out
CLIPPED_MAX = 0.2


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class FramesAreExposedTest(unittest.TestCase):

    def test_frames_are_exposed(self):
        for project in blender.projects():
            with self.subTest(project=project):
                render = probe_render.result(project)
                for frame in render["frames"]:
                    where = f"frame {frame['frame']}"
                    self.assertTrue(frame["finite"], f"{where} has NaN or inf pixels")
                    self.assertGreater(frame["mean"], DARK, f"{where} is black")
                    self.assertLess(frame["mean"], BRIGHT, f"{where} is washed out")
                    self.assertLess(frame["clipped"], CLIPPED_MAX,
                                    f"{where}: {frame['clipped']:.0%} of the pixels are blown out")

