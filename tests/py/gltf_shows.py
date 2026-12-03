"""Exit with 0 if the glTF or GLB file given shows its scene in any glTF
viewer, as scripts/gltf_ready.py makes it; for tests/sh/exports.sh. It
needs meshes, every material unlit, the colours of every mesh in a colour
attribute (COLOR_0), not all of them white, and at most one
animation, as viewers play one.

    python3 tests/py/gltf_shows.py build/<project>.glb
"""
import json
import struct
import sys
from pathlib import Path

# component types of accessors: struct format and the maximum of a
# normalized integer
COMPONENTS = {5126: ("f", None), 5121: ("B", 255), 5123: ("H", 65535)}
SIZES = {"VEC3": 3, "VEC4": 4}


def load(path):
    """The JSON of the file and its binary buffers."""
    data = path.read_bytes()
    if data[:4] == b"glTF":
        length = struct.unpack_from("<I", data, 12)[0]
        gltf = json.loads(data[20:20 + length])
        start = 20 + length + 8  # the BIN chunk after its length and type
        return gltf, [data[start:]]
    gltf = json.loads(data)
    return gltf, [(path.parent / buffer["uri"]).read_bytes()
                  for buffer in gltf["buffers"]]


def colors(gltf, buffers, index):
    """The RGB of every vertex of a COLOR_0 accessor, from 0 to 1."""
    accessor = gltf["accessors"][index]
    view = gltf["bufferViews"][accessor["bufferView"]]
    kind, maximum = COMPONENTS[accessor["componentType"]]
    size = SIZES[accessor["type"]]
    item = struct.calcsize("<" + kind * size)
    stride = view.get("byteStride", item)
    start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    buffer = buffers[view["buffer"]]
    for i in range(accessor["count"]):
        values = struct.unpack_from("<" + kind * size, buffer, start + i * stride)
        yield tuple(v / maximum if maximum else v for v in values[:3])


def problems(gltf, buffers):
    if not gltf.get("meshes"):
        yield "no meshes"
        return
    for material in gltf.get("materials", []):
        if "KHR_materials_unlit" not in material.get("extensions", {}):
            yield f"material {material.get('name')} is not unlit"
    seen = set()
    for mesh in gltf["meshes"]:
        for primitive in mesh["primitives"]:
            if "COLOR_0" not in primitive["attributes"]:
                yield f"mesh {mesh.get('name')} has no colours (COLOR_0)"
                continue
            seen.update(tuple(round(c, 2) for c in rgb) for rgb in
                        colors(gltf, buffers, primitive["attributes"]["COLOR_0"]))
    if not seen - {(1.0, 1.0, 1.0)}:
        yield "the colours are all white"
    if len(gltf.get("animations", [])) > 1:
        yield f"{len(gltf['animations'])} animations, where viewers play one"


if __name__ == "__main__":
    found = list(problems(*load(Path(sys.argv[1]))))
    for problem in found:
        print(f"{sys.argv[1]}: {problem}", file=sys.stderr)
    sys.exit(bool(found))
