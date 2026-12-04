"""A folder of scripts/ without __init__.py, as every project's folder is, is no
module and takes no name. Checked in a temporary repository.

Run: python3 -m unittest discover tests/py -p test_lets_a_folder_without_init_pass.py
"""
import tempfile
import unittest
from pathlib import Path

from name_taken import taken


class LetsAFolderWithoutInitPassTest(unittest.TestCase):

    def test_lets_a_folder_without_init_pass(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "scripts", "gadget").mkdir(parents=True)
            Path(root, "scripts", "gizmo.py").write_text("")
            self.assertFalse(taken("gadget", root))
            self.assertTrue(taken("gizmo", root))
