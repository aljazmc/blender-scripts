"""Exit with 0 if the name given is a Python keyword or a module that Python,
or scripts/, already has: project.sh new can't name a project after it.

Run from the root of the repository: python3 -I scripts/name_taken.py <name>
"""
import importlib.util
import keyword
import sys

name = sys.argv[1]
sys.path.append("scripts")
spec = importlib.util.find_spec(name)
# a folder without __init__.py has no origin and takes no name
sys.exit(0 if keyword.iskeyword(name) or spec and spec.origin else 1)
