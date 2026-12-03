"""Nothing animated flips: the camera turns at most CAMERA_TURN_MAX degrees
a frame, anything else at most about twice its own usual turns.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_nothing_flips.py
"""
import statistics
import unittest

import blender
import probe_animation

# a camera that turns more than this from one frame to the next flips or cuts
CAMERA_TURN_MAX = 15.0  # degrees a frame


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class NothingFlipsTest(unittest.TestCase):

    def test_nothing_flips(self):
        for project in blender.projects():
            with self.subTest(project=project):
                animation = probe_animation.result(project)
                for name, path in animation["paths"].items():
                    turns = sorted(t for _, t in probe_animation.steps(path))
                    if not turns:
                        continue
                    if name == animation["camera"]:
                        self.assertLessEqual(turns[-1], CAMERA_TURN_MAX,
                                             f"the camera turns {turns[-1]:.1f} degrees in one frame")
                    else:
                        # flapping wings turn fast, so compare with the object's own turns
                        usual = statistics.quantiles(turns, n=20)[18] if len(turns) > 19 else turns[-1]
                        self.assertLessEqual(turns[-1], 2 * usual + 2,
                                             f"{name} turns {turns[-1]:.1f} degrees in one frame, "
                                             f"usually up to {usual:.1f}")

