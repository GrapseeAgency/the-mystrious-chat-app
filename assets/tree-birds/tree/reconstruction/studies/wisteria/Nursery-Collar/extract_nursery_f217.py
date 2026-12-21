"""Extract exact evaluated R10 Wisteria f217 nursery detail; never save/render the master."""
import bpy
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

MASTER = "89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BIN = "0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SCENE = "Ochiba • Japanese wisteria"
STEM = "A · stem"
STAKE = "Fujidana · first split stake"
ROOTS = tuple(f"A · root{i}" for i in range(3))
TIES = tuple(f"Fujidana · loose young loop {i}" for i in range(1,4))
CAMERA = "Fujidana · matched front"
FRAME = 217

def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()

def need(condition, message):
    if not condition:
        raise RuntimeError(message)

def geometry_hash(vertices, faces):
    h = hashlib.sha256()
    for vertex in vertices:
        h.update(struct.pack("<3f", *vertex))
    for face in faces:
        h.update(struct.pack(f"<{len(face)+1}I", len(face), *face))
    return h.hexdigest()

def extract(output):
    path = Path(bpy.data.filepath).resolve(strict=True)
    need(path.stat().st_size == 104719949 and sha(path) == MASTER, "wrong immutable master")
    need(bpy.app.version == (4,3,2) and sha(Path(bpy.app.binary_path)) == BIN, "wrong authenticated Blender binary")
    need(not output.exists() and output.parent.is_dir(), "use a new output path")
    scene = bpy.data.scenes[SCENE]
    bpy.context.window.scene = scene
    need(scene.render.fps == 30 and scene.render.fps_base == 1 and scene.frame_start == 1, "wrong source timeline")
    scene.frame_set(FRAME)
    need(scene.frame_current == FRAME and scene.frame_subframe == 0, "wrong source time")
    layer = bpy.context.view_layer
    dg = bpy.context.evaluated_depsgraph_get()
    graph = {ob.original.name for ob in dg.objects}
    cam = scene.objects[CAMERA].evaluated_get(dg)
    need(cam.data.type == "ORTHO" and abs(cam.data.ortho_scale-6.52) < .0001, "unexpected native camera")
    need(cam.matrix_world.translation.y < -10, "unexpected original side")
    rows, absent = [], []
    total = 0
    for name in (STEM, STAKE, *ROOTS, *TIES):
        o = scene.objects[name]
        e = o.evaluated_get(dg)
        active = name in graph and o.visible_get(view_layer=layer) and not e.hide_viewport and not e.hide_render
        if not active and name in ROOTS:
            absent.append(name)
            continue
        need(active and o.type in {"MESH","CURVE"}, f"required source actor missing: {name}")
        me = e.to_mesh(preserve_all_data_layers=False)
        try:
            v = [list(e.matrix_world @ vertex.co) for vertex in me.vertices]
            f = [list(poly.vertices) for poly in me.polygons]
            need(v and f and all(math.isfinite(c) for p in v for c in p), f"empty/invalid native actor: {name}")
            need(max(abs(c) for p in v for c in p) < 10, f"native actor outside portable domain: {name}")
            total += len(v)
            need(total <= 85000 and len(f) <= 100000, "lightweight scope violated")
            rows.append({"name":name, "source_data":o.data.name, "type":o.type,
                         "native_materials":[m.name if m else None for m in me.materials],
                         "xyz":v, "faces":f,
                         "smooth":[bool(p.use_smooth) for p in me.polygons],
                         "material_ids":[p.material_index for p in me.polygons],
                         "geometry_sha256":geometry_hash(v,f)})
        finally:
            e.to_mesh_clear()
    need(any(row["name"] in ROOTS for row in rows), "no original active nursery root")
    for req in (STEM, STAKE):
        row = next(r for r in rows if r["name"] == req)
        z = [p[2] for p in row["xyz"]]
        need(min(z) < -.006 and max(z) > .16, f"{req}: nominal-grade witnesses absent")
    payload = {"schema":"anuxeve.wisteria-nursery.native-f217.v1",
               "origin":{"master_sha256":MASTER,"scene":SCENE,"frame":FRAME},
               "native_scene_camera":scene.camera.name,
               "reference_right":list(cam.matrix_world.to_3x3().col[0]),
               "absent_native_roots":absent,"actors":rows}
    need(sha(path) == MASTER, "master changed")
    raw = json.dumps(payload, ensure_ascii=False, separators=(",",":"), allow_nan=False).encode()
    need(len(raw) <= 20000000, "payload too large")
    with output.open("xb") as stream:
        stream.write(raw)
    print("EXACT_NURSERY_F217", total, len(raw), sha(output), [(r["name"],len(r["xyz"]),len(r["faces"])) for r in rows], flush=True)

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    need(len(args)==1, "pass output path")
    extract(Path(args[0]))
