"""scripts/template.py, the scene a new project starts from, builds in Blender
what every project needs: four seconds of animation at 30 frames a second in
full HD, rendered with EEVEE through its camera, with a light and a subject
that sways with a material of its own.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_the_template_builds_an_animated_scene.py
"""
import unittest

import blender

PROBE = """
import template
template.template()
scene = bpy.context.scene
subject = [o for o in scene.objects if o.type == "MESH"][0]
angles = []
for frame in (1, 31, 61, 91):
    scene.frame_set(frame)
    angles.append(round(math.degrees(subject.rotation_euler.z), 1))
emit({"engine": scene.render.engine, "fps": scene.render.fps,
      "frames": [scene.frame_start, scene.frame_end],
      "size": [scene.render.resolution_x, scene.render.resolution_y],
      "camera": scene.camera.name if scene.camera else None,
      "types": sorted(o.type for o in scene.objects),
      "materials": [m.name for m in subject.data.materials],
      "angles": angles})
"""


@unittest.skipIf(not blender.BLENDER, "needs blender on the PATH")
class TheTemplateBuildsAnAnimatedSceneTest(unittest.TestCase):

    def test_the_template_builds_an_animated_scene(self):
        scene = blender.probe(None, PROBE)
        self.assertEqual(scene["engine"], "BLENDER_EEVEE")
        self.assertEqual(scene["fps"], 30)
        self.assertEqual(scene["frames"], [1, 120])
        self.assertEqual(scene["size"], [1920, 1080])
        self.assertEqual(scene["camera"], "Camera")
        self.assertEqual(scene["types"], ["CAMERA", "LIGHT", "MESH"])
        self.assertEqual(scene["materials"], ["Subject"])
        # a sine of 40 degrees: still, at its widest, still, at its widest the other way
        self.assertEqual(scene["angles"], [0.0, 40.0, 0.0, -40.0])
