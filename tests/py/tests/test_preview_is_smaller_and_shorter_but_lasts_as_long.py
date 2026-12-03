"""With PREVIEW, load_project() of scripts/common.py renders at half
resolution and every fourth frame, at a quarter of the frame rate, into the
preview folder.

Run: python3 -m unittest discover tests/py -p test_preview_is_smaller_and_shorter_but_lasts_as_long.py
"""
import unittest

from load_common import load


class PreviewIsSmallerAndShorterButLastsAsLongTest(unittest.TestCase):

    def test_preview_is_smaller_and_shorter_but_lasts_as_long(self):
        output, scene = load(True)
        self.assertEqual(output, "build/preview/test-nothing00")
        self.assertEqual(scene.render.resolution_percentage, 50)
        self.assertEqual(scene.frame_step, 4)
        # a quarter of the frames at a quarter of the rate
        self.assertEqual(scene.render.fps / scene.render.fps_base, 7.5)

