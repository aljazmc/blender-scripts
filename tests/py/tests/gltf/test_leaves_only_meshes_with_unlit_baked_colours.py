"""scripts/gltf_ready.py leaves a project's scene as glTF can show it: no
curve, text or modifier left, and every mesh with a material shows unlit the
colours baked into its colour attribute, some of them bright. On
cyberpunk-butterfly00, whose own gltf_ready() swaps its grid first.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_leaves_only_meshes_with_unlit_baked_colours.py
"""
import unittest

import blender

PROJECT = "cyberpunk-butterfly00"
PROBE = """
from gltf_ready import COLOR, prepare
prepare(scene)
meshes = [o for o in scene.objects if o.type == "MESH" and o.data.materials]
result = {"types": sorted({o.type for o in scene.objects}),
          "modifiers": [o.name for o in meshes if any(m.show_render for m in o.modifiers)],
          "materials": sorted({s.material.name for o in meshes for s in o.material_slots}),
          "unbaked": [], "brightest": 0.0}
for o in meshes:
    attribute = o.data.color_attributes.get(COLOR)
    if attribute is None:
        result["unbaked"].append(o.name)
        continue
    values = [0.0] * (4 * len(attribute.data))
    attribute.data.foreach_get("color", values)
    rgb = [v for i, v in enumerate(values) if i % 4 != 3]
    result["brightest"] = max([result["brightest"]] + rgb)
emit(result)
"""


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
@unittest.skipUnless(PROJECT in blender.projects(), f"needs {PROJECT}")
class LeavesOnlyMeshesWithUnlitBakedColoursTest(unittest.TestCase):

    def test_leaves_only_meshes_with_unlit_baked_colours(self):
        scene = blender.probe(PROJECT, PROBE)
        self.assertFalse(set(scene["types"]) & {"CURVE", "FONT", "SURFACE", "META"},
                         scene["types"])
        self.assertEqual(scene["modifiers"], [])
        self.assertTrue(scene["materials"])
        self.assertLessEqual(set(scene["materials"]), {"Unlit", "Unlit Blended"})
        self.assertEqual(scene["unbaked"], [])
        self.assertGreater(scene["brightest"], 0.5)
