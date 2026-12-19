"""Reopen the actual rebuilt Yoshino; check saved and independently fetched scenes."""
import json
from pathlib import Path
import math
import sys

import bpy
import numpy as np

r7 = Path(bpy.data.filepath).resolve(strict=True)
rebuilt, author_log, result = map(Path, sys.argv[sys.argv.index("--") + 1:])
sys.path.insert(0, "/input")
sys.path.insert(0, "/input/Source")
from yoshino_r8_rebuild import NAME, PIN, PREFIX, BASE, MAX, digest, read_pose
from aperture import maps, arr, MOD

assert bpy.app.version[:3] == (4, 3, 2)
assert Path(bpy.data.filepath) == r7 and digest(r7) == BASE[r7.name]
author = next(json.loads(l) for l in author_log.read_text().splitlines()
              if l.startswith('{"authored_stalks":'))
assert author["input"] == r7.name and author["authored_stalks"] == 62 and author["templates"] == 21
frames = tuple(map(int, author["native_peak_displacement_m"]))

def scenes():
    return sorted((s.name, s.frame_start, s.frame_end, s.camera.name if s.camera else None,
                   tuple(sorted((m.name, m.frame) for m in s.timeline_markers)),
                   tuple(sorted(o.name for o in s.objects))) for s in bpy.data.scenes)

def templates():
    coll = bpy.data.collections[PIN]
    assert len(coll.objects) == 21 and not len(coll.children)
    return sorted(coll.objects, key=lambda o: o.name)

def un_subdivide(items):
    state = {}
    for o in items:
        sub = [(m, m.show_viewport) for m in o.modifiers if m.type == "SUBSURF"]
        state[o.name] = [(m.name, visible) for m, visible in sub]
        for modifier, _ in sub:
            modifier.show_viewport = False
    return state

old_scenes = scenes()
source = templates()
original_sub = un_subdivide(source)
layouts = {}
for o in source:
    _, _, rows, _ = maps(o)
    mesh = o.data
    tags = arr(mesh.attributes["floral_vertex"].data, "value", 1, "i") // 100
    fixed = np.ones(len(mesh.vertices), dtype=bool)
    comps = []
    for row in rows:
        mid = np.asarray(row["actual_middle_ring"])
        top = np.asarray(row["distal_ring_joins_same_cup"])
        cup = np.flatnonzero(tags == row["original_floret_storage_id"])
        fixed[np.r_[mid, top, cup]] = False
        comps.append(np.r_[top, cup])
    layouts[o.name] = (fixed, comps, tuple(m.name for m in o.modifiers))
assert sum(len(v[1]) for v in layouts.values()) == 62
old = {i: read_pose(source, i, arr) for i in frames}
assert "FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(rebuilt), use_scripts=False, load_ui=False)
assert Path(bpy.data.filepath) == rebuilt and scenes() == old_scenes
saved = templates()
assert original_sub == un_subdivide(saved)
for o in saved:
    ref = layouts[o.name][2]
    found = tuple(m.name for m in o.modifiers)
    slot = ref.index(MOD) + 1
    assert found == ref[:slot] + (NAME,) + ref[slot:], o.name
    assert o.modifiers[NAME].node_group.name == NAME
    assert all(o.data.attributes.get(PREFIX + s) for s in ("u", "v", "lag"))

peaks = {}
for frame in frames:
    p = read_pose(saved, frame, arr)
    limit = 0.
    for name, (fixed, comps, _) in layouts.items():
        diff = p[name] - old[frame][name]
        assert np.array_equal(p[name][fixed], old[frame][name][fixed]), (frame, name, "fixed base")
        assert all(np.max(np.linalg.norm(diff[c] - diff[c[0]], axis=1)) < 3e-7 for c in comps)
        limit = max(limit, float(np.linalg.norm(diff, axis=1).max()))
    assert limit <= MAX + 3e-7
    assert math.isclose(limit, author["native_peak_displacement_m"][str(frame)], rel_tol=1e-6, abs_tol=1e-10)
    peaks[str(frame)] = limit

report = dict(reopened=True, templates=21, rebuilt_stalks=62, native_sample_frames=len(frames),
              fixed_bases_and_cup_attachment_verified=True, original_r8_recovery=False,
              native_peak_shift_m=peaks)
with result.open("x", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("YOSHINO FRESH NATIVE", json.dumps(report, sort_keys=True), flush=True)
