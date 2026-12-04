"""project.sh new refuses the name of a module of scripts/, such as common or
template, which every project imports or starts from.

Run: python3 -m unittest discover tests/py -p test_refuses_a_module_of_scripts.py
"""
import unittest

from name_taken import taken


class RefusesAModuleOfScriptsTest(unittest.TestCase):

    def test_refuses_a_module_of_scripts(self):
        for name in ("common", "template", "gltf_ready"):
            with self.subTest(name=name):
                self.assertTrue(taken(name))
