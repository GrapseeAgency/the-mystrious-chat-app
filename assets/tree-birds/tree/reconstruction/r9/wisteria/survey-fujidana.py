"""Read-only Fujidana R9 support survey on the exact editable R8 Yasumi master."""
import hashlib
import json
from pathlib import Path

import bpy
import numpy as np

R8 = "c8d0c69a80b5bd3d94cf721d0a25a82ddcd3d4b5d38ed09ac2417d9f7b8aee06"
FRAMES = (1, 94, 155, 217, 320, 420, 527, 622, 726, 810, 978, 1016)
WOOD = ("A · stem", "A · root0", "A · root1", "A · root2",
        *(f"A · arm{i}" for i in range(6)),
        *(f"Training lateral • {i:02}" for i in range(8)),
        "Twining stem · 00", "Mature twin · 0", "Mature twin · 1")
SUPPORT_TOKENS = ("support", "trellis", "stake", "pergola", "rail",
                  "ground", "soil", "lattice", "timber", "cedar")


def decimal(value):
    return round(float(value), 5)


def xyz(v):
    return list(map(decimal, v))


def capture(o, dg):
    e = o.evaluated_get(dg)
    if e.hide_render and e.hide_viewport:
        return {"visible": False}
    m = np.asarray(e.matrix_world, dtype="d")
    if o.type != "MESH":
        return {"visible": not e.hide_render, "origin_m": xyz(m[:3, 3])}
    p = np.empty(3*len(e.data.vertices), dtype="f")
    e.data.vertices.foreach_get("co", p)
    p = p.reshape((-1, 3)) @ m[:3, :3].T + m[:3, 3]
    assert len(p), f"visible native mesh is empty: {o.name}"
    stride = np.argmin(p[:, 2])
    # Broad bounds and true surface samples, not a guessed centerline.
    piv = xyz(p[stride])
    maxr = np.argmax(np.linalg.norm(p[:, :2]-m[:2, 3], axis=1))
    return {"visible": not e.hide_render, "bounds_m": [xyz(p.min(0)), xyz(p.max(0))],
            "origin_m": xyz(m[:3, 3]), "lowest_surface_m": piv,
            "furthest_lateral_surface_m": xyz(p[maxr]), "vertices": len(p)}


def survey():
    s = bpy.context.scene
    assert (s.frame_start, s.frame_end) == (1, 1092), "native R8 clock required"
    with Path(bpy.data.filepath).open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == R8, "not the pinned rebuilt R8"
    previous = s.frame_current
    names = [n for n in WOOD if bpy.data.objects.get(n)]
    assert all(f"A · arm{i}" in names for i in range(6))
    candidates = sorted(o.name for o in s.objects if
                        o.type in {"MESH", "CURVE", "EMPTY"} and any(t in o.name.lower() for t in SUPPORT_TOKENS))
    assert len(candidates) < 120, "inspect support names explicitly before changing any"
    frames = {}
    try:
        for f in FRAMES:
            s.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            frames[f] = {n: capture(bpy.data.objects[n], dg) for n in names}
            if f in (1, 94, 420, 726, 978):
                frames[f]["existing_support_or_ground"] = {
                    n: capture(bpy.data.objects[n], dg) for n in candidates}
    finally:
        s.frame_set(previous)
    cameras = [[o.name, o.data.type, xyz(o.location), decimal(o.data.ortho_scale)]
               for o in s.objects if o.type == "CAMERA" and
               any(k in o.name.lower() for k in ("whole", "ground", "wide", "arch", "winter", "training"))]
    print("FUJIDANA_NATIVE_SURVEY " + json.dumps(
        {"baseline_sha256": R8, "scene": s.name, "scene_objects": len(s.objects),
         "timeline_markers": [(x.name, x.frame) for x in s.timeline_markers],
         "support_names": candidates, "cameras": cameras, "frames": frames}, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    survey()
