"""A name that no module and no keyword has is free for a new project.

Run: python3 -m unittest discover tests/py -p test_lets_a_free_name_pass.py
"""
import unittest

from name_taken import taken


class LetsAFreeNamePassTest(unittest.TestCase):

    def test_lets_a_free_name_pass(self):
        for name in ("gadget00", "butterfly01", "lighthouse"):
            with self.subTest(name=name):
                self.assertFalse(taken(name))
