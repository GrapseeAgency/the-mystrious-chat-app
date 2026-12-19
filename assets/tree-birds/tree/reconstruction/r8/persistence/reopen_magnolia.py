"""Read-only Blender 4.3.2 receipt for the actual saved Magnolia R8 V2 output.
Start with the exact R7 master open. Invoke with -- followed by the saved R8 path.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("magnolia_taper", HERE / "taper.py")
taper = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(taper)


def sha_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def top(mesh):
    digest = hashlib.sha256()
    for items, attribute, width in ((mesh.edges, "vertices", 2),
                                    (mesh.loops, "vertex_index", 1),
                                    (mesh.polygons, "loop_total", 1),
                                    (mesh.polygons, "material_index", 1)):
        data = np.empty(len(items) * width, dtype="<i4")
        items.foreach_get(attribute, data)
        digest.update(np.asarray((len(items),), dtype="<i8").tobytes())
        digest.update(data.tobytes())
    return len(mesh.vertices), digest.hexdigest()


def coord_sig(mesh, sides=None, seat=0):
    keys = mesh.shape_keys
    blocks = tuple(keys.key_blocks) if keys else ()
    contents = [mesh.vertices, *(b.data for b in blocks)]
    sig = hashlib.sha256()
    rings = 0
    for rows in contents:
        coords = taper.xyz(rows)
        if sides:
            coords, n, _ = taper.tapered(coords, sides, seat)
            rings += n
        sig.update(coords.astype("<f4", copy=False).tobytes())
    key_info = tuple((b.name, b.frame, b.interpolation) for b in blocks)
    return (top(mesh), key_info, sig.hexdigest()), rings


def snapshot(expect):
    report = {}
    for tag, prefix in taper.SCOPES:
        scene, = [s for s in bpy.data.scenes if s.name.startswith(tag + " ")]
        targets, support, axes, spurs = taper.select(scene, prefix)
        mapped = {o.name: o for o in targets}
        woods = {}
        protected_meshes = {}
        cameras = {}
        count = 0
        for o in sorted(scene.objects, key=lambda o: o.name):
            if o.get("V67 ID"):
                key = o["V67 ID"]
                on = expect and o.name in mapped
                sig, changed = coord_sig(o.data, taper.SECTIONS[o["branch order"]] if on else None,
                                         support.get(key, 0))
                woods[key] = (o.name, o["branch order"], o.get("support"), o.get("Parent knot"), sig)
                count += bool(changed)
            elif o.type == "MESH":
                # These are the real, unchanged organ emitter cages, source donors and roots
                # directly referenced by the scene. Include coordinates, keys and polygon/edge topology.
                protected_meshes[o.name] = coord_sig(o.data)[0]
            elif o.type == "CAMERA":
                a = o.data
                cameras[o.name] = (a.name, a.type, a.sensor_fit, a.sensor_width, a.sensor_height,
                                   a.clip_start, a.clip_end)
        report[tag] = (scene.name, scene.camera.name, woods, protected_meshes, cameras,
                       taper.photograph(scene, targets), axes, spurs, count)
    return report


if bpy.app.version[:3] != (4, 3, 2):
    raise RuntimeError("stock Blender 4.3.2 required")
arg, = sys.argv[sys.argv.index("--") + 1:]
output = Path(arg).resolve(strict=True)
parent = Path(bpy.data.filepath)
parent_hash = sha_file(parent)
output_hash = sha_file(output)
if parent_hash != taper.PARENT_SHA or parent_hash == output_hash or parent.resolve() == output:
    raise RuntimeError("wrong parent or unchanged output")
baseline = snapshot(True)
if bpy.ops.wm.open_mainfile(filepath=str(output), load_ui=False, use_scripts=False) != {"FINISHED"}:
    raise RuntimeError("failed to reopen saved output")
if Path(bpy.data.filepath).resolve() != output:
    raise RuntimeError("not inspecting the nominated saved output")
saved = snapshot(False)
rows = {}
for tag in baseline:
    scene, cam, wood, meshes, cams, oldposes, axes, spurs, target_count = baseline[tag]
    scene2, cam2, wood2, meshes2, cams2, newposes, axes2, spurs2, _ = saved[tag]
    if (scene, cam, axes, spurs) != (scene2, cam2, axes2, spurs2):
        raise RuntimeError(f"{tag}: changed scene, active camera or wood/branch counts")
    if wood != wood2:
        raise RuntimeError(f"{tag}: V67 exact expected coordinates, keys or topology mismatch")
    if meshes != meshes2 or cams != cams2:
        raise RuntimeError(f"{tag}: protected mesh or camera source mismatch")
    changed = []
    for f, (held, transforms, geometry) in oldposes.items():
        if (held, transforms) != newposes[f][:2]:
            raise RuntimeError(f"{tag}: held meshes / cameras / organ instances differ at frame {f}")
        if geometry != newposes[f][2]:
            changed.append(f)
    if changed != [9564, 9933] or target_count != {"01": 140, "04": 258}[tag]:
        raise RuntimeError(f"{tag}: expected taper coverage mismatch ({target_count}, {changed})")
    rows[tag] = {"checked_v67_axes": axes, "expected_changed_twigs": target_count,
                 "protected_mesh_objects": len(meshes), "protected_cameras": len(cams),
                 "checked_native_frames": list(oldposes), "evaluated_wood_changed_frames": changed}
print("MAGNOLIA FRESH NATIVE " + json.dumps({"verification": "magnolia-r8-v2-reopened", "original_r8_recovery": False,
                  "parent_sha256": parent_hash, "output_sha256": output_hash,
                  "output_bytes": output.stat().st_size, "scenes": rows}, sort_keys=True), flush=True)
