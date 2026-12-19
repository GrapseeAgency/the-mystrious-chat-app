"""Verify a full reconstructed Yasumi .blend by reopening it against exact R7.

blender -b --disable-autoexec Wisteria-Nenrin.blend -t 1 --python-exit-code 17 \
  --python verify-yasumi.py -- Wisteria-Yasumi-Reconstructed.blend

Keep this verifier beside the published yasumi.py. Neither file is modified.
"""
import hashlib
import json
import os
from pathlib import Path
from runpy import run_path
import sys

import bpy
from mathutils import Euler

recipe = run_path(str(Path(__file__).with_name("yasumi.py")))
HOOKS, FRAMES, ENTRY, EXIT, ANCHOR, DELTA = (recipe[n] for n in
    ("HOOKS", "FRAMES", "ENTRY", "EXIT", "ANCHOR", "DELTA"))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def channels(action, include_delta=False):
    if action is None:
        return ()
    return tuple(sorted(
        (c.data_path, c.array_index, c.extrapolation, c.mute, c.group.name if c.group else None,
         tuple((tuple(k.co), tuple(k.handle_left), tuple(k.handle_right), k.interpolation,
                k.handle_left_type, k.handle_right_type) for k in c.keyframe_points))
        for c in action.fcurves if include_delta or c.data_path != DELTA))


def seated(child):
    return (child.name, child.parent.name, child.parent_type, child.parent_bone,
            tuple(child.parent_vertices), tuple(tuple(v) for v in child.matrix_parent_inverse),
            child.data.name, channels(child.animation_data.action, True))


def scene_state():
    s = bpy.context.scene
    assert (s.frame_start, s.frame_end) == (1, 1092)
    assert s.timeline_markers["Young dormant vine"].frame == ANCHOR
    assert len(bpy.data.objects) > 1000, "isolated or truncated master"
    hooks = [bpy.data.objects[n] for n in HOOKS]
    families = tuple(map(recipe["descendants"], hooks))
    assert tuple(tuple(c.name for c in family) for family in families) == (
        ("Bronze primordium • 00",), (), ("Bronze primordium • 02",), ())
    inventory = (
        tuple(sorted((o.name, o.type, o.parent.name if o.parent else None,
                      o.data.name if o.data else None) for o in bpy.data.objects)),
        tuple(sorted((x.name, x.frame_start, x.frame_end, x.camera.name if x.camera else None,
                      tuple((m.name, m.frame) for m in x.timeline_markers))
                     for x in bpy.data.scenes)),
        tuple(seated(c) for family in families for c in family),
    )
    return hooks, inventory, recipe["world_samples"](s, hooks, families)


def verify_action(h, old_name, old_channels):
    assigned = h.animation_data.action
    donor = bpy.data.actions[old_name]
    assert assigned != donor and h["Yasumi · original action"] == donor.name
    assert donor.use_fake_user and channels(donor, True) == old_channels, h.name
    assert channels(assigned) == old_channels, (h.name, "unchanged source channels")
    delta = sorted((c for c in assigned.fcurves if c.data_path == DELTA), key=lambda c:c.array_index)
    assert [c.array_index for c in delta] == [0,1,2] and len(delta) == 3, h.name
    frames = tuple(ENTRY + i/4 for i in range((EXIT-ENTRY)*4+1))
    for c in delta:
        assert not c.mute and c.extrapolation == "CONSTANT" and not c.modifiers
        assert tuple(k.co.x for k in c.keyframe_points) == frames
        assert all(k.interpolation == "LINEAR" for k in c.keyframe_points)
        assert c.evaluate(ENTRY-1) == c.evaluate(EXIT+1) == 0.0
    source = [donor.fcurves.find(recipe["PATH"], index=i) for i in range(3)]
    rest = [c.evaluate(ANCHOR) for c in source]
    for f in frames:
        w = recipe["rest_weight"](f)
        original = [c.evaluate(f) for c in source]
        expected = Euler([(1-w)*v+w*r for v,r in zip(original,rest)], "XYZ").to_quaternion()
        actual = (Euler([c.evaluate(f) for c in delta], "XYZ").to_quaternion()
                  @ Euler(original, "XYZ").to_quaternion())
        assert abs(actual.dot(expected)) > 1 - 2e-6, (h.name, f, "delta orientation")


def main():
    assert bpy.app.version == (4, 3, 2)
    assert not os.environ.get("YASUMI_ISOLATED_AUDIT"), "full saved-scene verifier"
    arguments = sys.argv[sys.argv.index("--")+1:]
    assert len(arguments) == 1
    parent = Path(bpy.data.filepath).resolve(strict=True)
    saved = Path(arguments[0]).resolve(strict=True)
    assert parent != saved and saved.suffix == ".blend" and sha(parent) == recipe["R7"]

    hooks, old_inventory, before = scene_state()
    originals = [(h.animation_data.action.name, channels(h.animation_data.action, True)) for h in hooks]
    bpy.ops.wm.open_mainfile(filepath=str(saved), load_ui=False, use_scripts=False)
    assert Path(bpy.data.filepath).resolve() == saved
    hooks, new_inventory, after = scene_state()
    assert old_inventory == new_inventory, "full object graph, cameras, calendar, or original buds changed"
    for h,(old,fp) in zip(hooks, originals):
        verify_action(h, old, fp)

    for frame in FRAMES:
        assert before[frame][0] == after[frame][0], (frame, "visible protected collar, stem and root")
        for h,a,b in zip(HOOKS, before[frame][1], after[frame][1]):
            assert a[3:] == b[3:] and len(a[1]) == len(b[1]) and len(a[2]) == len(b[2])
            if a[0] is not None:
                assert b[0] is not None and a[0].translation == b[0].translation, (frame,h,"base")
            for x,y in zip(a[2], b[2]):
                assert x[0] == y[0] and x[3:] == y[3:], (frame,x[0],"visibility")
                assert (x[1] is None) == (y[1] is None)
                if x[1] is not None:
                    assert recipe["close_matrix"](x[1], y[1]), (frame,x[0],"visible original seat")
            if frame <= ENTRY or frame >= EXIT:
                assert a == b, (frame,h,"outside rest")
    arcs = {}
    for i,name in enumerate(HOOKS):
        raw, calm = (recipe["max_arc"](x, i) for x in (before, after))
        assert raw > 1.0 and calm < min(0.1, raw*.2), (name,raw,calm)
        arcs[name] = {"original_mm": round(raw, 6), "reconstructed_mm": round(calm, 6)}
    receipt = {"source_sha256": recipe["R7"], "master_sha256": sha(saved),
               "master_bytes": saved.stat().st_size, "dates": FRAMES, "hooks": arcs,
               "bud_seats": [b[0] for b in new_inventory[2]],
               "original_r8": False, "full_blender_reopen": True}
    print("WISTERIA FRESH NATIVE " + json.dumps(receipt, sort_keys=True, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    main()
