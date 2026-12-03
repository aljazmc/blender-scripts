"""cyberpunk-butterfly09: found on an old VHS tape.

The scene, colors and flight of cyberpunk-butterfly00, played back from a
worn videotape: anamorphic lens flares, a curved CRT picture with color
fringes, scanlines, grain, a tracking band rolling down the picture and
glitches that tear the colors apart. Shows off:
- the compositor as a node group: Glare in Bloom and Streaks modes, Lens
  Distortion with dispersion, Translate, Displace;
- per-pixel math in the compositor: Image Coordinates and Scene Time feed
  math and noise nodes that draw the scanlines, the grain, the vignette and
  the tracking band;
- keyframed compositor values: the RGB split and the tearing of the
  glitches, frame by frame;
- a text object parented to the camera: the player's on-screen display.
"""

import math

import bpy

from butterfly00 import (
    FPS, FRAMES, add_butterfly, add_camera, add_world, animate, clear_scene,
    color, emission_material, map_range, math_node, mix_color, node,
    setup_scene,
)


# --- VHS -------------------------------------------------------------------

# (second, RGB split in pixels on each frame) of each glitch
GLITCHES = ((1.3, (14, -9, 22, 6)), (3.6, (-12, 18, 9)),
            (5.2, (20, -16, 10, 26, -6)), (7.7, (-18, 8)),
            (9.0, (11, -22, 15, 4)))
CALM_SPLIT = 2.5  # pixels of RGB split between the glitches


def glitch_frames():
    """{frame: RGB split} of the frames that glitch."""
    frames = {}
    for second, splits in GLITCHES:
        first = round(second * FPS) + 1
        for step, split in enumerate(splits):
            frames[first + step] = split
    return frames


def key_every_frame(socket, values):
    """Keyframe socket.default_value on every frame, values(frame)."""
    for frame in range(1, FRAMES + 1):
        socket.default_value = values(frame)
        socket.keyframe_insert("default_value", frame=frame)


def anamorphic_flares(tree, image):
    """The horizontal flares of an anamorphic lens."""
    flares = node(tree, "CompositorNodeGlare",
                  [("Image", image), ("Type", 'Streaks'),
                   ("Quality", 'High'), ("Threshold", 1.0),
                   ("Strength", 0.55), ("Streaks", 2),
                   ("Streaks Angle", 0.0), ("Fade", 0.94),
                   ("Diagonal", False),
                   ("Tint", color("#7af6ff"))])
    return flares.outputs["Image"]


def tracking_tear(tree, image, y, seconds, glitches):
    """The tracking band rolls down and tears the picture sideways;
    glitches tear all of it. Returns the torn picture, the band and the
    noise that shakes it."""
    tear = node(tree, "ShaderNodeValue", label="Tear").outputs[0]
    key_every_frame(tear, lambda frame: 1.0 if frame in glitches else 0.0)
    band_center = math_node(tree, 'SUBTRACT', 1.0, math_node(
        tree, 'FRACT', math_node(tree, 'MULTIPLY', seconds, 0.13)))
    band = map_range(tree, math_node(tree, 'ABSOLUTE', math_node(
        tree, 'SUBTRACT', y, band_center)), 0.0, 0.05, 1.0, 0.0, 'SMOOTHSTEP')
    wobble = node(tree, "ShaderNodeTexNoise",
                  [("W", math_node(tree, 'MULTIPLY', seconds, 9.0)),
                   ("Scale", 1.0), ("Detail", 2.0),
                   ("Vector", node(tree, "ShaderNodeCombineXYZ",
                                   [("Y", math_node(tree, 'MULTIPLY', y,
                                                    40.0))]).outputs[0])],
                  noise_dimensions='4D').outputs["Fac"]
    shake = math_node(tree, 'MULTIPLY', math_node(tree, 'SUBTRACT', wobble,
                                                  0.5),
                      math_node(tree, 'MULTIPLY_ADD', tear, 60.0,
                                math_node(tree, 'MULTIPLY', band, 70.0)))
    image = node(tree, "CompositorNodeDisplace",
                 [("Image", image), ("Extension X", 'Extend'),
                  ("Displacement", node(tree, "ShaderNodeCombineXYZ",
                                        [("X", shake)]).outputs[0])]
                 ).outputs[0]
    return image, band, wobble


def rgb_split(tree, image, glitches):
    """Red and blue drift apart, wildly while glitching."""
    split = node(tree, "ShaderNodeValue", label="RGB Split").outputs[0]
    key_every_frame(split, lambda frame: glitches.get(frame, CALM_SPLIT))
    channels = []
    for name, sign in (("Red", 1.0), ("Green", 0.0), ("Blue", -1.0)):
        moved = node(tree, "CompositorNodeTranslate",
                     [("Image", image), ("Extension X", 'Extend'),
                      ("X", math_node(tree, 'MULTIPLY', split, sign))])
        channels.append(node(tree, "CompositorNodeSeparateColor",
                             [("Image", moved.outputs[0])]).outputs[name])
    return node(tree, "CompositorNodeCombineColor",
                [("Red", channels[0]), ("Green", channels[1]),
                 ("Blue", channels[2])]).outputs[0]


def worn_screen(tree, image, where, row, seconds):
    """Scanlines, grain and a darker rim: one factor that dims the
    picture."""
    lines = math_node(tree, 'SINE', math_node(tree, 'MULTIPLY', row,
                                              2 * math.pi / 3))
    lines = map_range(tree, lines, -1.0, 1.0, 0.78, 1.0)
    grain = node(tree, "ShaderNodeTexNoise",
                 [("Vector", where.outputs["Normalized"]),
                  ("W", math_node(tree, 'MULTIPLY', seconds, 37.0)),
                  ("Scale", 420.0), ("Detail", 0.0)],
                 noise_dimensions='4D').outputs["Fac"]
    grain = map_range(tree, grain, 0.3, 0.7, 0.9, 1.08)
    centered = node(tree, "ShaderNodeVectorMath",
                    [(0, where.outputs["Normalized"]), (1, (0.5, 0.5, 0.0))],
                    operation='DISTANCE').outputs["Value"]
    rim = map_range(tree, centered, 0.35, 0.75, 1.0, 0.45, 'SMOOTHSTEP')
    dim = math_node(tree, 'MULTIPLY', math_node(tree, 'MULTIPLY', lines,
                                                grain), rim)
    return node(tree, "ShaderNodeMix", [(0, 1.0), (6, image), (7, dim)],
                data_type='RGBA', blend_type='MULTIPLY').outputs[2]


def add_vhs(scene):
    """Plays the picture, bloom included, back from the tape: extends the
    compositor node group of add_bloom()."""
    tree = scene.compositing_node_group
    tree.name = "VHS"
    output = next(n for n in tree.nodes if n.bl_idname == "NodeGroupOutput")
    image = output.inputs[0].links[0].from_socket
    glitches = glitch_frames()

    image = anamorphic_flares(tree, image)

    # where a pixel is, from 0 to 1, and what the clock says
    where = node(tree, "CompositorNodeImageCoordinates", [("Image", image)])
    xy = node(tree, "ShaderNodeSeparateXYZ",
              [(0, where.outputs["Normalized"])])
    y = xy.outputs["Y"]
    row = node(tree, "ShaderNodeSeparateXYZ",
               [(0, where.outputs["Pixel"])]).outputs["Y"]
    seconds = node(tree, "CompositorNodeSceneTime").outputs["Seconds"]

    image, band, wobble = tracking_tear(tree, image, y, seconds, glitches)
    image = rgb_split(tree, image, glitches)
    # the bulging glass of a CRT, with color fringes towards its edges
    image = node(tree, "CompositorNodeLensdist",
                 [("Image", image), ("Distortion", 0.06),
                  ("Dispersion", 0.035), ("Fit", True)]).outputs[0]
    image = worn_screen(tree, image, where, row, seconds)
    # the band itself is a smear of brighter noise
    image = node(tree, "ShaderNodeMix",
                 [(0, math_node(tree, 'MULTIPLY', band, 0.35)), (6, image),
                  (7, mix_color(tree, wobble, color("#3b0a5c"),
                                color("#e0ffff")))],
                 data_type='RGBA', blend_type='SCREEN').outputs[2]

    tree.links.new(image, output.inputs[0])


def add_display(camera):
    """The player's PLAY sign in the top left corner of the picture."""
    text = bpy.data.curves.new("Display", 'FONT')
    text.body = "PLAY ▶"
    text.size = 0.045
    text.extrude = 0.0
    sign = bpy.data.objects.new("Display", text)
    bpy.context.collection.objects.link(sign)
    sign.parent = camera
    # 1 m in front of a 30 mm lens, which sees 0.6 m to either side
    sign.location = (-0.5, 0.25, -1.0)
    sign.data.materials.append(emission_material(
        "Display", color("#e0ffff"), 2.0))
    sign.visible_shadow = False
    return sign


def butterfly09():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    add_vhs(scene)
    butterfly, wings = add_butterfly()
    camera = add_camera()
    add_display(camera)
    animate(butterfly, wings, camera)
    scene.frame_set(1)
