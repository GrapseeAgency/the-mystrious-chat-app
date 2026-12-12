"""Optional Blender inspector for the exact generated OBJ. No third-party files."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def args():
    parser = argparse.ArgumentParser()
    parser.add_argument("scene", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--resolution", type=int, default=416)
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:])


def area(name, position, power, width, color):
    bpy.ops.object.light_add(type="AREA", location=position)
    ob = bpy.context.object
    ob.name = name
    ob.data.energy = power
    ob.data.shape = "DISK"
    ob.data.size = width
    ob.data.color = color
    ob.rotation_euler = (Vector((0.0, 0.0, 1.6)) - ob.location).to_track_quat("-Z", "Y").to_euler()


def run(a):
    if not 256 <= a.resolution <= 1400:
        raise ValueError("resolution must be between 256 and 1400")
    manifest = json.loads((a.scene / "manifest.json").read_text())
    a.output.mkdir(parents=True, exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(
        filepath=str((a.scene / "magnolia.obj").resolve()), forward_axis="NEGATIVE_Y", up_axis="Z",
        use_split_objects=True,
    )
    editable = [ob for ob in bpy.context.scene.objects if ob.type == "MESH"]
    expected = sum(manifest["counts"].values())
    if len(editable) != expected:
        raise ValueError(f"Expected {expected} editable objects, imported {len(editable)}")
    if not any(ob.name == "trunk" for ob in editable):
        raise ValueError("Original trunk ID was not retained")
    if any(not ob.data.polygons for ob in editable):
        raise ValueError("Empty mesh imported")

    bpy.ops.object.camera_add(location=(5.7, -8.1, 3.6))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 8.8
    camera.rotation_euler = (Vector((0.0, 0.0, 2.32)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    s = bpy.context.scene
    s.camera = camera
    s.world = bpy.data.worlds.new("Studio sky")
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.35, .38, .43, 1.0)
    bg.inputs["Strength"].default_value = .37
    area("Key", (-2.5, -4.6, 6), 610, 5.0, (1, .89, .81))
    area("Fill", (5, 1.5, 5.7), 520, 4.5, (.79, .87, 1))
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.02))
    ground = bpy.context.object
    ground.name = "Neutral review ground"
    groundmat = bpy.data.materials.new("Neutral review ground")
    groundmat.diffuse_color = (.15, .17, .145, 1)
    ground.data.materials.append(groundmat)
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.use_denoising = False
    s.cycles.samples = 12
    s.render.resolution_x = a.resolution
    s.render.resolution_y = a.resolution
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = str((a.output / "preview.png").resolve())
    if not a.render:
        s.render.film_transparent = False
    scene_path = (a.output / "magnolia.blend").resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(scene_path), compress=True)
    if a.render:
        bpy.ops.render.render(write_still=True)
    receipt = {"blender": bpy.app.version_string, "meshObjects": len(editable), "expected": expected,
               "phase": manifest["name"], "saved": scene_path.name, "rendered": a.render}
    (a.output / "import-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    run(args())
