"""load_project() of scripts/common.py stops with a message when the project
is missing or unknown.

Run: python3 -m unittest discover tests/py -p test_exits_with_a_message_on_a_bad_project.py
"""
import sys
import unittest
from unittest import mock

from load_common import common


class ExitsWithAMessageOnABadProjectTest(unittest.TestCase):

    def test_exits_with_a_message_on_a_bad_project(self):
        cases = {
            "no arguments": (["blender", "-b", "-P", "exportpng.py"],
                             "usage: blender -b -P <script> -- <project>"),
            "no project": (["blender", "-b", "-P", "exportpng.py", "--"],
                           "usage: blender -b -P <script> -- <project>"),
            "unknown project": (["blender", "--", "no-such-project"],
                                "project not found: "),
        }
        for case, (argv, message) in cases.items():
            with self.subTest(case), mock.patch.object(sys, "argv", argv):
                with self.assertRaises(SystemExit) as raised:
                    common.load_project("build")
                self.assertIn(message, str(raised.exception.code))

