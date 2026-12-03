"""cyberpunk-butterfly05: glass and chrome over a rain-wet grid.

The scene, colors and flight of cyberpunk-butterfly00, after the rain: the
wings are iridescent glass, the body polished chrome, and the grid a wet
mirror with puddles that reflects the sun, the neon and the butterfly.
Shows off:
- EEVEE ray tracing: reflections on the floor, the chrome and the glass,
  and refraction through the wings;
- the Principled BSDF's thin film: soap-bubble iridescence over glass that
  is thicker towards the wing tips;
- a layered floor shader: the grid's emission over a glossy surface whose
  roughness follows a noise texture, so puddles stay sharp while the rest
  blurs.
"""

import bpy

from butterfly00 import (
    SCALE, add_butterfly, add_camera, add_world, animate, clear_scene, color,
    map_range, math_node, node, setup_scene,
)


# --- glass and chrome ------------------------------------------------------

def principled(material):
    return next(n for n in material.node_tree.nodes
                if n.bl_idname == "ShaderNodeBsdfPrincipled")


def glass_wings():
    """Clear, thin glass tinted by the reference's paint, with a thin film
    from 300 nm at the root to 800 nm at the tips and a faint inner glow."""
    material = bpy.data.materials["Wing"]
    tree = material.node_tree
    shader = principled(material)

    uv = node(tree, "ShaderNodeUVMap").outputs[0]
    distance = node(tree, "ShaderNodeVectorMath", [(0, uv)],
                    operation='LENGTH').outputs["Value"]
    ripples = node(tree, "ShaderNodeTexNoise", [("Vector", uv),
                                                ("Scale", 3.0),
                                                ("Detail", 2.0)])
    film = math_node(tree, 'MULTIPLY_ADD', ripples.outputs["Fac"], 250.0,
                     map_range(tree, distance, 0.0, 480 * SCALE, 200.0,
                               650.0))
    for name, value in (("Roughness", 0.03), ("IOR", 1.75),
                        ("Transmission Weight", 0.9),
                        ("Thin Film IOR", 1.35), ("Emission Strength", 0.25),
                        ("Coat Weight", 0.3), ("Coat Roughness", 0.02)):
        shader.inputs[name].default_value = value
    tree.links.new(film, shader.inputs["Thin Film Thickness"])
    # Blender 5.2 and later: no bending of the view through the thin wings;
    # earlier versions refract as through solid glass
    if "Thin Wall" in shader.inputs:
        shader.inputs["Thin Wall"].default_value = True
    material.use_raytrace_refraction = True


def chrome(name, strength):
    """Polished metal in the reference's colors, still glowing a little."""
    shader = principled(bpy.data.materials[name])
    shader.inputs["Metallic"].default_value = 1.0
    shader.inputs["Roughness"].default_value = 0.06
    shader.inputs["Emission Strength"].default_value = strength


def wet_ground():
    """The grid's emission over black, glossy asphalt with mirror-smooth
    puddles."""
    tree = bpy.data.materials["Ground"].node_tree
    emission = next(n for n in tree.nodes
                    if n.bl_idname == "ShaderNodeEmission")
    output = next(n for n in tree.nodes
                  if n.bl_idname == "ShaderNodeOutputMaterial")

    coordinates = node(tree, "ShaderNodeTexCoord").outputs["Object"]
    puddles = node(tree, "ShaderNodeTexNoise",
                   [("Vector", coordinates), ("Scale", 0.09),
                    ("Detail", 4.0), ("Roughness", 0.55)]).outputs["Fac"]
    roughness = map_range(tree, puddles, 0.45, 0.6, 0.32, 0.015,
                          'SMOOTHSTEP')
    asphalt = node(tree, "ShaderNodeBsdfPrincipled",
                   [("Base Color", color("#05010f")), ("Roughness", roughness),
                    ("Specular IOR Level", 0.75), ("Coat Weight", 0.0)])
    layered = node(tree, "ShaderNodeAddShader")
    tree.links.new(emission.outputs[0], layered.inputs[0])
    tree.links.new(asphalt.outputs[0], layered.inputs[1])
    tree.links.new(layered.outputs[0], output.inputs["Surface"])


def glass_and_chrome(scene):
    scene.eevee.use_raytracing = True
    scene.eevee.ray_tracing_method = 'SCREEN'
    scene.eevee.ray_tracing_options.resolution_scale = '1'
    scene.eevee.ray_tracing_options.trace_max_roughness = 0.4
    scene.eevee.use_fast_gi = True
    glass_wings()
    for name, strength in (("Body", 0.25), ("Head", 0.3),
                           ("Antennae", 1.2)):
        chrome(name, strength)
    wet_ground()
    # the lamps' highlights would blind the wet floor: it mirrors the sun
    # and the neon instead
    for light in bpy.data.lights:
        light.specular_factor = 0.15


def butterfly05():
    clear_scene()
    scene = setup_scene()
    add_world(scene)
    butterfly, wings = add_butterfly()
    glass_and_chrome(scene)
    camera = add_camera()
    animate(butterfly, wings, camera)
    scene.frame_set(1)
