"""Through every frame the subject (what is animated, apart from the camera
and lights) stays in front of the camera, with its centre inside the
picture and big enough to see.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_the_subject_stays_in_the_picture.py
"""
import unittest

import blender
import probe_animation

# the subject's centre stays at least this far inside the frame's edges
MARGIN = 0.05  # of the frame's width and height
# and the subject is at least this tall or wide in the picture
SIZE_MIN = 0.05  # of the frame's height or width


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class TheSubjectStaysInThePictureTest(unittest.TestCase):

    def test_the_subject_stays_in_the_picture(self):
        for project in blender.projects():
            with self.subTest(project=project):
                animation = probe_animation.result(project)
                near, far = animation["clip"]
                for name, frames in animation["views"].items():
                    for view in frames:
                        where = f"{name} at frame {view['frame']}"
                        self.assertTrue(near < view["depth"] < far,
                                        f"{where} is {view['depth']:.2f} m from the camera, "
                                        f"outside its clipping range {near}..{far}")
                        self.assertTrue(MARGIN <= view["x"] <= 1 - MARGIN
                                        and MARGIN <= view["y"] <= 1 - MARGIN,
                                        f"{where} leaves the picture: its centre is at "
                                        f"({view['x']:.2f}, {view['y']:.2f}) of the frame")
                        self.assertGreaterEqual(max(view["width"], view["height"]), SIZE_MIN,
                                                f"{where} is too small to see")

