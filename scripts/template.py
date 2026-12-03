import math

import bpy

FPS = 30
FRAMES = 120


def clear_scene():
    for collection in (bpy.data.objects, bpy.data.meshes, bpy.data.materials,
                       bpy.data.cameras, bpy.data.lights):
        for block in list(collection):
            collection.remove(block)


def setup_scene():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.fps = FPS
    scene.render.fps_base = 1
    scene.frame_start = 1
    scene.frame_end = FRAMES
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    return scene


def add_world(scene):
    scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.02, 0.03, 0.08, 1)


def add_subject():
    bpy.ops.mesh.primitive_monkey_add()
    subject = bpy.context.object
    material = bpy.data.materials.new("Subject")
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.9, 0.3, 0.05, 1)
    subject.data.materials.append(material)
    return subject


def add_light(scene):
    light = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
    light.data.energy = 3
    light.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(light)


def add_camera(scene):
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.location = (0, -6, 0)
    camera.rotation_euler = (math.radians(90), 0, 0)
    scene.collection.objects.link(camera)
    scene.camera = camera


def animate(subject):
    """Sway around the vertical axis, in a loop."""
    for frame in range(1, FRAMES + 1):
        phase = 2 * math.pi * (frame - 1) / FRAMES
        subject.rotation_euler.z = math.radians(40) * math.sin(phase)
        subject.keyframe_insert("rotation_euler", index=2, frame=frame)


def template():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    subject = add_subject()
    add_light(scene)
    add_camera(scene)
    animate(subject)
    scene.frame_set(1)
