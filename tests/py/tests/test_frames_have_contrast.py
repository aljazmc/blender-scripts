"""Test renders across the animation have contrast: none is a flat,
featureless picture.

Renders at 160x90 with few samples, about a second a frame.
Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_frames_have_contrast.py
"""
import unittest

import blender
import probe_render

# standard deviation of luminance: below is a flat, featureless picture
CONTRAST_MIN = 0.04


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class FramesHaveContrastTest(unittest.TestCase):

    def test_frames_have_contrast(self):
        for project in blender.projects():
            with self.subTest(project=project):
                render = probe_render.result(project)
                for frame in render["frames"]:
                    self.assertGreater(frame["std"], CONTRAST_MIN,
                                       f"frame {frame['frame']} is flat (std {frame['std']:.3f})")

