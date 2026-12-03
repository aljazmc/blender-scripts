"""Hiding the subject changes the test render: the subject shows.

Renders at 160x90 with few samples, about a second a frame.
Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_the_subject_shows.py
"""
import unittest

import blender
import probe_render

# mean change when the subject is hidden: below, the subject doesn't show
SUBJECT_MIN = 0.005


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class TheSubjectShowsTest(unittest.TestCase):

    def test_the_subject_shows(self):
        for project in blender.projects():
            with self.subTest(project=project):
                render = probe_render.result(project)
                if "subject" not in render:
                    continue  # nothing animated besides the camera
                subject = render["subject"]
                self.assertGreater(subject["change"], SUBJECT_MIN,
                                   f"hiding {', '.join(subject['names'])} hardly changes the picture")

