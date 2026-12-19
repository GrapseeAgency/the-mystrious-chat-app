"""Reconstruct the R8 Magnolia taper from the pinned R7 master, not an original R8 restore.

Blender 4.3.2, archived source https://github.com/GrapseeAgency/the-mystrious-chat-app/commit/ae7025417ea8b970620a3bb5cebb45eec799f677
blender --background --factory-startup --disable-autoexec R7.blend --python-exit-code 7 --python magnolia_r8_taper.py
Add -- --output /new/place.blend only after approving the audit. No other files are written.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np

PARENT_SHA = "30e577980d7adc9670cb64ebdc695dcc5ff7a06b50cdcbcc1c9757ba450b1936"
SECTIONS = (28, 16, 11, 8, 6)  # inherited V67 authored tube topology, Rings source
SCOPES = (("01", "Field / "), ("04", "Profile / "))


def xyz(data):
    a = np.empty(len(data) * 3, np.float32)
    data.foreach_get("co", a)
    return a.reshape(-1, 3)


def tapered(points, sides, keep_through):
    if len(points) % sides or len(points) < 4 * sides or not np.isfinite(points).all():
        raise ValueError("not a finite V67 ring cage")
    p = points.reshape(-1, sides, 3).astype(np.float64)
    centers = p.mean(axis=1)
    step = np.linalg.norm(np.diff(centers, axis=0), axis=1)
    along = np.r_[0., np.cumsum(step)]
    length = along[-1]
    edited = points.copy()
    if length < .012:  # degenerate/unemerged shape in the native growth keys stays identical
        return edited, 0, 0.
    radial = p - centers[:, None, :]
    rad = np.linalg.norm(radial, axis=2).mean(axis=1)
    # Gradual thinning only on the free distal half; never shorten the twig,
    # move the terminal bud seat, or round off the supporting basal rings.
    u = np.clip((along / length - .50) / .50, 0., 1.)
    strength = .24 + .10 * np.clip(length / .42, 0., 1.)
    factor = 1. - strength * u**2 * (3. - 2. * u)
    # Never pinch out the native bark or enlarge an already smaller taper.
    active = (u > 0.) & (rad > .0015) & (np.arange(len(p)) > keep_through)
    factor[active] = np.maximum(factor[active], .0015 / rad[active])
    if not active.any():
        return edited, 0, 0.
    shaped = edited.reshape(-1, sides, 3)
    shaped[active] = centers[active, None, :] + radial[active] * factor[active, None, None]
    if not np.array_equal(shaped[~active], points.reshape(-1, sides, 3)[~active]):
        raise ValueError("protected ring moved")
    drift = float(np.abs(shaped.mean(axis=1, dtype=np.float64) - centers).max())
    if drift > 8e-7 or (factor[active] > 1.).any():
        raise ValueError("centerline drift or radius expansion")
    return edited, int(active.sum()), drift


def select(scene, prefix):
    axes = [o for o in scene.objects if o.get("V67 ID")]
    by_id = {o["V67 ID"]: o for o in axes}
    if len(axes) != len(by_id):
        raise ValueError(f"duplicate V67 IDs in {scene.name}")
    spurs = json.loads(bpy.data.texts[prefix + "Spur index"].as_string())
    if len(axes) != 1016 or not spurs or any(len(r) != 6 for r in spurs):
        raise ValueError(f"unexpected R7 source schema in {scene.name}")
    supported = {}
    def reserve(owner, knot):
        if owner in by_id:
            if not np.isfinite(float(knot)) or float(knot) < 0.:
                raise ValueError(f"invalid insertion knot: {owner!r} {knot!r}")
            # Preserve the complete seat strip and one adjacent ring beyond that strip.
            protected = int(np.ceil(float(knot))) + 1
            supported[owner] = max(supported.get(owner, 0), protected)
    for o in axes:
        if o.get("support") in by_id:
            reserve(o["support"], o["Parent knot"])
    for r in spurs:
        reserve(r[1], r[2])
    candidates = [o for o in axes if o["branch order"] in (3, 4)]
    for o in candidates:
        if o.type != "MESH" or o.data.users != 1 or o.data.shape_keys is None or o.data.shape_keys.use_relative:
            raise ValueError(f"unexpected V67 woody owner: {o.name}")
    return sorted(candidates, key=lambda o: o["V67 ID"]), supported, len(axes), len(spurs)


def photograph(scene, targets):
    prior = bpy.context.window.scene
    old_frame = scene.frame_current
    old_subframe = scene.frame_subframe
    bpy.context.window.scene = scene
    names = {o.name for o in targets}
    held_objects = [o for o in scene.objects if o.name not in names and
        (o.get("V67 ID") or o.type == "CAMERA" or "First Wood" in o.name or "Root flare" in o.name or
         "Afterlight / settled" in o.name)]
    out = {}
    try:
        for f in (1222, 3770, 9564, 9933):
            scene.frame_set(f)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            held = hashlib.sha256()
            wood = hashlib.sha256()
            target_matrices = hashlib.sha256()
            for it in dg.object_instances:
                if it.is_instance:
                    # Snapshot existing instance transforms and donor identity before/after.
                    held.update(str((it.parent.name, it.object.name, it.persistent_id)).encode())
                    held.update(np.asarray(it.matrix_world, "<f4").tobytes())
            for o in held_objects:
                e = o.evaluated_get(dg)
                held.update(o.name.encode() + np.asarray(e.matrix_world, "<f4").tobytes())
                if e.type == "MESH" and not e.hide_render:
                    held.update(xyz(e.data.vertices).tobytes())
                elif e.type == "CAMERA":
                    held.update(np.asarray((e.data.lens, e.data.ortho_scale, e.data.shift_x,
                                            e.data.shift_y), "<f4").tobytes())
            for o in targets:
                e = o.evaluated_get(dg)
                target_matrices.update(o.name.encode() + np.asarray(e.matrix_world, "<f4").tobytes())
                if not e.hide_render:
                    wood.update(xyz(e.data.vertices).tobytes())
            out[f] = (held.hexdigest(), target_matrices.hexdigest(), wood.hexdigest())
    finally:
        scene.frame_set(old_frame, subframe=old_subframe)
        bpy.context.window.scene = prior
    return out


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, help="new .blend; omit for read-only audit")
    parser.add_argument("--check-native", action="store_true", help="validate frames before and after in memory")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    original = Path(bpy.data.filepath)
    with original.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PARENT_SHA:
            raise ValueError("wrong R7 source fingerprint")
    if bpy.app.version[:3] != (4, 3, 2):
        raise ValueError("use stock Blender 4.3.2")
    if args.output is not None and (args.output.suffix != ".blend" or args.output.exists()):
        raise ValueError("output must be a new .blend path")
    report = {"parent_sha256": PARENT_SHA, "original_r8_recovery": False, "scenes": {}}
    for key, prefix in SCOPES:
        scene, = [s for s in bpy.data.scenes if s.name.startswith(key + " ")]
        objects, support, axis_count, spur_count = select(scene, prefix)
        baseline = None
        if args.check_native:
            baseline = photograph(scene, objects)
        counts = Counter()
        drift = 0.
        for o in objects:
            seat = support.get(o["V67 ID"], 0)
            sides = SECTIONS[o["branch order"]]
            changed = 0
            native_mesh = o.data
            for data in [native_mesh.vertices, *(k.data for k in native_mesh.shape_keys.key_blocks)]:
                before = xyz(data)
                after, n, d = tapered(before, sides, seat)
                drift = max(drift, d)
                changed += n
                if n and (args.output is not None or args.check_native):
                    data.foreach_set("co", np.ascontiguousarray(after.ravel()))
            if changed:
                counts["edited_terminal_twigs"] += 1
                counts["edited_ring_poses"] += changed
                if seat:
                    counts["tapered_beyond_protected_insertions"] += 1
                if args.output is not None or args.check_native:
                    native_mesh.update()
        if not counts["edited_terminal_twigs"]:
            raise ValueError(f"empty taper in {scene.name}")
        report["scenes"][key] = dict(scene=scene.name, axes=axis_count, spurs=spur_count,
                                    woody_candidates=len(objects), max_axis_drift_m=drift, **counts)
        if baseline is not None:
            after = photograph(scene, objects)
            values = []
            for frame, (held, axial, wood) in baseline.items():
                held2, axial2, wood2 = after[frame]
                if held != held2 or axial != axial2:
                    raise ValueError(f"scene identity changed at {scene.name} f{frame}")
                values.append({"frame": frame, "evaluated_wood_changed": wood != wood2,
                               "organ_instances_roots_cameras_and_unselected_wood_exact": True})
            if not any(row["evaluated_wood_changed"] for row in values):
                raise ValueError(f"no evaluated wood change in {scene.name}")
            report["scenes"][key]["native_sample"] = values
    print(json.dumps(report, sort_keys=True), flush=True)
    if args.output is not None:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()), copy=True, compress=True)


if __name__ == "__main__":
    run()
