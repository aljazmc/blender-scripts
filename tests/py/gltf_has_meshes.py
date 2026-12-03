"""Exit with 0 if the glTF file given has meshes; for tests/sh/exports.sh."""
import json
import sys

with open(sys.argv[1]) as gltf:
    sys.exit(not json.load(gltf)["meshes"])
