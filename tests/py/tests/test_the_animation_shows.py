"""Test renders across the animation differ from each other: the animation
shows.

Renders at 160x90 with few samples, about a second a frame.
Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_the_animation_shows.py
"""
import unittest

import blender
import probe_render

# mean change of luminance between frames: below, the animation doesn't show
CHANGE_MIN = 0.003


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class TheAnimationShowsTest(unittest.TestCase):

    def test_the_animation_shows(self):
        for project in blender.projects():
            with self.subTest(project=project):
                render = probe_render.result(project)
                if len(render["frames"]) < 2:
                    continue  # a still
                for (a, b), change in zip(zip(render["frames"], render["frames"][1:]), render["changes"]):
                    self.assertGreater(change, CHANGE_MIN,
                                       f"frames {a['frame']} and {b['frame']} look the same")

