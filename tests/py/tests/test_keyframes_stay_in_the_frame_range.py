"""Every keyframe lies inside the project's frame range.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_keyframes_stay_in_the_frame_range.py
"""
import unittest

import blender
import probe_animation


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class KeyframesStayInTheFrameRangeTest(unittest.TestCase):

    def test_keyframes_stay_in_the_frame_range(self):
        for project in blender.projects():
            with self.subTest(project=project):
                animation = probe_animation.result(project)
                start, end = animation["frames"]
                for owner, (first, last) in animation["keys"].items():
                    self.assertGreaterEqual(first, start, f"{owner} has keys before frame {start}")
                    self.assertLessEqual(last, end, f"{owner} has keys after frame {end}")

