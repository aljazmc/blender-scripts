"""Nothing animated jumps: a step much longer than the usual ones is a
teleport, from a missing or misplaced keyframe.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_nothing_jumps.py
"""
import statistics
import unittest

import blender
import probe_animation


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class NothingJumpsTest(unittest.TestCase):

    def test_nothing_jumps(self):
        # a step much longer than the usual ones is a teleport: a missing or
        # misplaced keyframe
        for project in blender.projects():
            with self.subTest(project=project):
                animation = probe_animation.result(project)
                for name, path in animation["paths"].items():
                    distances = sorted(d for d, _ in probe_animation.steps(path))
                    if not distances or distances[-1] < 1e-6:
                        continue
                    usual = statistics.quantiles(distances, n=4)[2] if len(distances) > 3 else distances[-1]
                    self.assertLessEqual(distances[-1], 5 * usual + 0.01,
                                         f"{name} jumps {distances[-1]:.3f} m in one frame, "
                                         f"usually {usual:.3f} m")

