"""Export the scene of a project to glTF, with its .bin next to it, made
to fit glTF first.

glTF has no shader nodes: a colour made by nodes (a gradient, a pattern) is
exported as plain white, and lights and bloom are left to the viewer. So:

- the project gets its say first: its script may define gltf_ready(scene)
  to swap what glTF can't show for what it can, as the cyberpunk-butterfly
  projects do with their grid;
- a mesh with no surface to see, such as a box of fog, is left out: glTF has
  no volumes;
- what glTF can't animate is frozen at the frame of the still image
  (exportpng.py): every mesh with modifiers, such as Geometry Nodes, becomes
  the mesh they make, with the materials they set and without its shape
  keys, and every curve and text becomes a mesh;
- every mesh gets its colours baked into a colour attribute with Cycles at
  that frame, the emission where there is one and the base colour elsewhere,
  and its transparency where a Mix Shader blends a Transparent BSDF in; then
  every material becomes unlit (KHR_materials_unlit) and shows that
  attribute, so the neon looks as it does in Blender's renders, under any
  light.

The emission is scaled down to a brightness of at most 1, keeping its hue,
since glTF colours stop there.
"""
import os
import runpy
import sys

import bpy

COLOR = "gltf_color"
# below this an emission is too dark to be meant as the colour
DARK = 0.02


def surface_input(material):
    """The Surface input of the active output of material, or None."""
    if material is None or material.node_tree is None:
        return None
    for node in material.node_tree.nodes:
        if node.type == 'OUTPUT_MATERIAL' and node.is_active_output:
            return node.inputs["Surface"]
    return None


def surface_shader(material):
    """The node that makes the surface of material, or None."""
    surface = surface_input(material)
    return surface.links[0].from_node if surface and surface.is_linked else None


def blend(material):
    """For a surface that a Mix Shader blends with a Transparent BSDF: the
    output of its opaque shader and how opaque it is (a socket or a number,
    and whether to invert it); else None."""
    mix = surface_shader(material)
    if mix is None or mix.type != 'MIX_SHADER':
        return None
    factor, first, second = mix.inputs
    for clear, shader, invert in ((first, second, False),
                                  (second, first, True)):
        if (clear.is_linked and clear.links[0].from_node.type == 'BSDF_TRANSPARENT'
                and shader.is_linked):
            opacity = (factor.links[0].from_socket if factor.is_linked
                       else factor.default_value)
            return shader.links[0].from_socket, opacity, invert
    return None


def visible(obj):
    """Whether obj has a surface to see: not only a volume or transparent."""
    def seen(material):
        shader = surface_shader(material)
        return shader is not None and shader.type != 'BSDF_TRANSPARENT'
    return any(seen(m) for m in obj.data.materials)


def bake(obj, kind):
    """Bake one kind ('EMIT' or 'DIFFUSE') of obj into its colour attribute
    and return the colours, one RGBA tuple per vertex."""
    mesh = obj.data
    attribute = (mesh.color_attributes.get(COLOR)
                 or mesh.color_attributes.new(COLOR, 'FLOAT_COLOR', 'POINT'))
    mesh.color_attributes.active_color = attribute
    for other in bpy.context.view_layer.objects:
        other.select_set(other == obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type=kind, pass_filter={'COLOR'}, target='VERTEX_COLORS')
    return [tuple(value.color) for value in attribute.data]


def opaque_surfaces(materials):
    """Link the opaque shader of every blended material straight to its
    output, and return how to undo it."""
    undo = []
    for material in materials:
        blended = blend(material)
        if blended:
            surface = surface_input(material)
            mix = surface.links[0].from_socket
            material.node_tree.links.new(blended[0], surface)
            undo.append((material, mix, surface))
    return undo


def opacity_surfaces(materials):
    """Make every material emit its opacity as grey, 1 where it is opaque,
    and return the nodes to remove after the bake."""
    added = []
    for material in materials:
        tree = material.node_tree
        surface = surface_input(material)
        emission = tree.nodes.new("ShaderNodeEmission")
        added.append((tree, emission))
        blended = blend(material)
        if blended is None:
            emission.inputs["Color"].default_value = (1, 1, 1, 1)
        else:
            _, opacity, invert = blended
            value = opacity
            if invert or not isinstance(opacity, float):
                flip = tree.nodes.new("ShaderNodeMath")
                flip.operation = 'SUBTRACT' if invert else 'ADD'
                flip.inputs[0].default_value = 1.0 if invert else 0.0
                if isinstance(opacity, float):
                    flip.inputs[1].default_value = opacity
                else:
                    tree.links.new(opacity, flip.inputs[1])
                added.append((tree, flip))
                value = flip.outputs[0]
            if isinstance(value, float):
                emission.inputs["Color"].default_value = (value,) * 3 + (1,)
            else:
                tree.links.new(value, emission.inputs["Color"])
        added.append((tree, surface, surface.links[0].from_socket
                      if surface.is_linked else None))
        tree.links.new(emission.outputs[0], surface)
    return added


def bake_colors(obj):
    """Bake the colour of every vertex of obj as rendered without light: its
    emission scaled to a brightness of 1 at most, or its base colour where it
    doesn't glow, with its opacity as alpha. Return whether any of it is see
    through."""
    materials = {m for m in obj.data.materials if surface_input(m)}
    undo = opaque_surfaces(materials)
    emission = bake(obj, 'EMIT')
    base = bake(obj, 'DIFFUSE')
    for material, mix, surface in undo:
        material.node_tree.links.new(mix, surface)

    if undo:
        added = opacity_surfaces(materials)
        opacity = [glow[0] for glow in bake(obj, 'EMIT')]
        for entry in added:
            if len(entry) == 2:
                entry[0].nodes.remove(entry[1])
            elif entry[2] is not None:
                entry[0].links.new(entry[2], entry[1])
    else:
        opacity = [1.0] * len(emission)

    colors = []
    for glow, flat, alpha in zip(emission, base, opacity):
        peak = max(glow[:3])
        rgb = (tuple(c / max(peak, 1.0) for c in glow[:3]) if peak > DARK
               else flat[:3])
        colors.append(rgb + (min(max(alpha, 0.0), 1.0),))
    obj.data.color_attributes[COLOR].data.foreach_set(
        "color", [c for color in colors for c in color])
    return bool(undo)


def unlit_material(name, blended):
    """Unlit, the colour attribute as is; with blended, its alpha too."""
    material = bpy.data.materials.new(name)
    tree = material.node_tree
    tree.nodes.clear()
    attribute = tree.nodes.new("ShaderNodeVertexColor")
    attribute.layer_name = COLOR
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    if blended:
        clear = tree.nodes.new("ShaderNodeBsdfTransparent")
        mix = tree.nodes.new("ShaderNodeMixShader")
        tree.links.new(attribute.outputs["Alpha"], mix.inputs[0])
        tree.links.new(clear.outputs[0], mix.inputs[1])
        tree.links.new(attribute.outputs["Color"], mix.inputs[2])
        tree.links.new(mix.outputs[0], output.inputs["Surface"])
        material.surface_render_method = 'BLENDED'
    else:
        tree.links.new(attribute.outputs["Color"], output.inputs["Surface"])
    return material


def freeze(scene):
    """Turn the objects that glTF can't keep as they are into plain meshes,
    as they look at the current frame."""
    for obj in [obj for obj in scene.objects
                if obj.type in ('CURVE', 'FONT', 'SURFACE', 'META')
                or (obj.type == 'MESH'
                    and any(m.show_render for m in obj.modifiers))]:
        for other in bpy.context.view_layer.objects:
            other.select_set(other == obj)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target='MESH')
        if obj.data.shape_keys:
            obj.shape_key_clear()


def prepare(scene, hook=None):
    """Make scene fit glTF, after hook, the project's own gltf_ready(), if
    any."""
    if hook:
        hook(scene)

    for obj in [obj for obj in scene.objects
                if obj.type == 'MESH' and obj.data.materials
                and not visible(obj)]:
        bpy.data.objects.remove(obj)

    frame = scene.frame_current
    scene.frame_set(scene.frame_end // 2)
    freeze(scene)

    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 1
    scene.cycles.device = 'CPU'
    meshes = [obj for obj in scene.objects
              if obj.type == 'MESH' and obj.data.materials
              and obj.visible_get() and len(obj.data.vertices)]
    blended = {obj for obj in meshes if bake_colors(obj)}
    scene.frame_set(frame)

    unlit = unlit_material("Unlit", False)
    see_through = unlit_material("Unlit Blended", True)
    for obj in meshes:
        for slot in obj.material_slots:
            slot.material = see_through if obj in blended else unlit


def project_script():
    """The script of the project passed after "--", which builds its scene:
    scripts/<theme>-<name>/<name>.py."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not args:
        sys.exit("usage: blender -b -P <script> -- <project>")
    project = args[0]
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), project,
                          project.rsplit("-", 1)[-1] + ".py")
    if not os.path.isfile(script):
        sys.exit(f"project not found: {os.path.dirname(script)}")
    return script


project = runpy.run_path(project_script())
output = project["load_project"]("build")
prepare(bpy.context.scene, project.get("gltf_ready"))

bpy.ops.export_scene.gltf(
    filepath=output + ".gltf",
    export_format="GLTF_SEPARATE",
    use_active_collection=True,
    export_cameras=True,
    export_bake_animation=True,
    export_animation_mode="SCENE",
    export_anim_scene_split_object=False,  # one animation, as viewers play one
    export_extras=True,  # the view of the 3D gallery
    export_apply=True
)
