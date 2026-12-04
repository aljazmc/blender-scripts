"""The Python tests, one test a file. unittest discover finds them here, as a
package, and puts tests/py first on sys.path, so they import the helpers
there: blender, probe_*, load_common, name_taken.

Run all: python3 -m unittest discover tests/py
Run one: python3 -m unittest discover tests/py -p test_nothing_flips.py
"""
