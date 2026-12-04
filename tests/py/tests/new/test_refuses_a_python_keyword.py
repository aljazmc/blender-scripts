"""project.sh new refuses a keyword of Python, such as class, as a project's
name: the module and its function could not have it.

Run: python3 -m unittest discover tests/py -p test_refuses_a_python_keyword.py
"""
import unittest

from name_taken import taken


class RefusesAPythonKeywordTest(unittest.TestCase):

    def test_refuses_a_python_keyword(self):
        for name in ("class", "lambda", "None"):
            with self.subTest(name=name):
                self.assertTrue(taken(name))
