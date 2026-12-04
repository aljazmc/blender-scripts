"""Runs scripts/name_taken.py in this Python process, so coverage.py measures
it, as project.sh runs it: from the root of a repository, here ROOT or a
temporary one. Not a test itself."""
import importlib
import os
import runpy
import sys

import blender


def taken(name, root=blender.ROOT):
    """True when project.sh new would refuse the name: name_taken.py exits
    with 0."""
    path, argv, cwd = list(sys.path), sys.argv, os.getcwd()
    # scripts/ is a relative entry of sys.path: forget what Python found in
    # another folder of that name
    sys.path_importer_cache.pop("scripts", None)
    importlib.invalidate_caches()
    os.chdir(root)
    sys.argv = ["name_taken.py", name]
    try:
        runpy.run_path(str(blender.SCRIPTS / "name_taken.py"), run_name="__main__")
    except SystemExit as exit_:
        return exit_.code == 0
    finally:
        os.chdir(cwd)
        sys.argv = argv
        sys.path[:] = path
    raise AssertionError("name_taken.py did not exit")
