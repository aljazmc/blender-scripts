"""project.sh new refuses the name of a module Python has, such as json: the
project's module would hide it from every script.

Run: python3 -m unittest discover tests/py -p test_refuses_a_module_of_python.py
"""
import unittest

from name_taken import taken


class RefusesAModuleOfPythonTest(unittest.TestCase):

    def test_refuses_a_module_of_python(self):
        for name in ("json", "os", "math"):
            with self.subTest(name=name):
                self.assertTrue(taken(name))
