"""Apply editable, local-girth-driven bark finish to the original ramified tree.

Usage: blender -b original.blend --python-exit-code 2 --python author_bark_maturation.py -- output.blend
The input is never written. No vertices, transforms, leaf keys, or bone tracks change.
"""
from pathlib import Path
import json
import sys

import bpy


def author(destination):
    scene = bpy.context.scene
    wood = [obj for obj in scene.objects if obj.get("kind") == "source-wood"]
    leaves = [obj for obj in scene.objects if obj.get("kind") == "source-leaf"]
    roots = [obj for obj in wood if not obj.get("source_parent_id")]
    assert len(roots) == 1, "Expected the editable ramified tree, with one original root"
    assert wood and leaves and all(obj.data.shape_keys for obj in wood)
    assert all(len(obj.data.materials) == 1 for obj in wood)
    original = roots[0].data.materials[0]
    assert all(obj.data.materials[0] == original for obj in wood)
    material = original.copy()
    material.name = "Cortex | juvenile grain and developing fissures"
    nodes, links = material.node_tree.nodes, material.node_tree.links
    surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    normal_socket = surface.inputs["Normal"]
    previous_normal = normal_socket.links[0].from_socket if normal_socket.is_linked else None
    for link in list(normal_socket.links):
        links.remove(link)

    coordinates = nodes.new("ShaderNodeTexCoord")
    coordinates.label = "Organ-local grain; not linked to camera"
    anisotropic = nodes.new("ShaderNodeVectorMath")
    anisotropic.operation = "MULTIPLY"
    anisotropic.inputs[1].default_value = (1.0, 1.0, 0.115)
    links.new(coordinates.outputs["Generated"], anisotropic.inputs[0])
    grain = nodes.new("ShaderNodeTexNoise")
    grain.label = "Original elongated fine bark valleys"
    grain.inputs["Scale"].default_value = 14.0
    grain.inputs["Detail"].default_value = 3.0
    grain.inputs["Roughness"].default_value = 0.61
    links.new(anisotropic.outputs["Vector"], grain.inputs["Vector"])
    relief = nodes.new("ShaderNodeValToRGB")
    relief.label = "Soft fissure shoulders without geometric displacement"
    relief.color_ramp.interpolation = "EASE"
    relief.color_ramp.elements[0].position = 0.36
    relief.color_ramp.elements[0].color = (0.07, 0.07, 0.07, 1)
    relief.color_ramp.elements[1].position = 0.57
    relief.color_ramp.elements[1].color = (0.68, 0.68, 0.68, 1)
    links.new(grain.outputs["Fac"], relief.inputs["Fac"])

    info = nodes.new("ShaderNodeObjectInfo")
    separate = nodes.new("ShaderNodeSeparateColor")
    separate.mode = "RGB"
    links.new(info.outputs["Color"], separate.inputs["Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.label = "Display relief follows this support’s own radius"
    bump.inputs["Distance"].default_value = 0.00062
    links.new(separate.outputs["Red"], bump.inputs["Strength"])
    links.new(relief.outputs["Color"], bump.inputs["Height"])
    if previous_normal is not None:
        links.new(previous_normal, bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], normal_socket)

    for index, node in enumerate((coordinates, anisotropic, grain, relief, info, separate, bump)):
        node.location = (-1090 + (index % 4) * 240, -520 - (index // 4) * 300)

    for obj in wood:
        basis = obj.data.shape_keys
        collar = basis.key_blocks.get("Radius t 0.0000")
        assert collar is not None, obj.name
        obj.data.materials[0] = material
        # Key weight is already measured in metres in this authored scene.
        curve = obj.driver_add("color", 0)
        driver = curve.driver
        driver.type = "SCRIPTED"
        var = driver.variables.new()
        var.name = "r"
        var.type = "SINGLE_PROP"
        target = var.targets[0]
        target.id_type = "KEY"
        target.id = basis
        target.data_path = collar.path_from_id("value")
        # Style transfer only, not conversion to a measured bark thickness.
        driver.expression = "max(0,min(0.55,(r-0.001)*53))"
        obj["bark_finish_scope"] = "Local rendered relief only. Actual girth is the original axial skin."
    material["depth_scope"] = "No displacement, measured tissue depth, species or load claim."
    scene["bark_maturation"] = "Rendered cortical relief develops locally from that same support's exact scene radius."
    scene["bark_maturation_scope"] = "Isolated editable visual study. No app, no bird contact, no medical/biological-age inference."

    original_frame = scene.frame_current
    checkpoints = []
    for day in (0, 156, 335, 515, 720):
        scene.frame_set(day)
        current = roots[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
        radius = current.data.shape_keys.key_blocks["Radius t 0.0000"].value
        finish = current.color[0]
        assert abs(finish - max(0, min(0.55, (radius - 0.001) * 53))) < 3e-6, (day, radius, finish)
        checkpoints.append({"day": day, "collar_radius_m": radius, "relief_strength": finish})
    assert all(b["collar_radius_m"] >= a["collar_radius_m"] for a, b in zip(checkpoints, checkpoints[1:]))
    assert checkpoints[-1]["relief_strength"] > checkpoints[0]["relief_strength"]
    scene.frame_set(original_frame)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)
    result = {"scope": "synthetic ramified lineage; visual cortex response only",
              "editable_woody_supports": len(wood), "editable_leaf_objects": len(leaves),
              "fixed_geometry": True, "checkpoints": checkpoints}
    destination.with_suffix(".bark-check.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) != 1:
        raise SystemExit("Supply one output .blend path after --")
    out = Path(args[0]).resolve()
    if out.suffix != ".blend" or str(out) == bpy.data.filepath:
        raise SystemExit("Output must be a different .blend path")
    author(out)
