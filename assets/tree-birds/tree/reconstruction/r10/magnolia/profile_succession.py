"""Magnolia R10: the Light-trained form opens its lower arms before its crown.

Apply only to the exact published Magnolia R9 .blend with Blender 4.3.2.
The already verified R9 staggered study used the same timing on both forms.
This alternative uses a dedicated, quicker lower-shoulder tempo and delayed
upper spread on the narrow, portrait-profile form. The orchard is untouched.
The two forms retain their existing animated topology, organs, and cameras.

Examples:
  blender -b --disable-autoexec Magnolia-R9-Open-Dome-Rebuilt.blend -t 1 \
    --python-exit-code 7 --python profile_succession.py -- --audit
  # Add --save /absolute/new.blend to persist a separate editable candidate.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

PARENT_SHA = "61e0f1f45b70030829708edb10c8402cfbeed3c1d295446fa70cff6ce155529b"
PARENT_BYTES = 90972298
PROFILE_SCENE = "04 • Anuxeve | Light-trained form"
PROFILE_CAMERA = "Grove • full profile"
GROUP = "R9 Magnolia | profile | protected collar"
MODIFIER = "R9 Open Dome | long branches beneath the crown"
PORTS = {"Spread": "Mature shoulder weight", "Settle": "Age-weighted lowering"}
PRIOR = "Spreading begins after juvenile growth"
LABEL = "R10 Magnolia | succession of lower boughs"
COLLAR = .58
LOWER_SCAFFOLD_ID = "trunk-lateSkirtLeft"
ZONES = (5.10, 8.95)  # Undeformed heights above the original collar, not displayed heights.
WINDOWS = {
    "Spread": ((4200., 6850.), (4910., 8650.)),
    "Settle": ((4425., 7490.), (5100., 8650.)),
}
START, END = 4200., 8650.
MID = 6250


def smooth(t):
    t = np.clip(t, 0., 1.)
    return t * t * (3. - 2. * t)


def weight(q, frame, key):
    lo, hi = WINDOWS[key]
    h = smooth((q - ZONES[0]) / (ZONES[1] - ZONES[0]))
    a = lo[0] + (hi[0] - lo[0]) * h
    b = lo[1] + (hi[1] - lo[1]) * h
    return smooth((frame - a) / (b - a))


def area(q, a, b):
    t = np.clip((q - a) / (b - a), 0., 1.)
    return (b-a) * (t**3 - .5 * t**4) + np.maximum(q-b, 0.)


def offset(points, frame, old=False):
    x, y, z = np.moveaxis(points, -1, 0)
    q = np.maximum(z - COLLAR, 0.)
    a = smooth((frame - START) / (END - START))
    h = a if old else weight(q, frame, "Spread")
    v = a if old else weight(q, frame, "Settle")
    shoulder = smooth(q/1.80) * (1. - .45 * smooth((q-5.40)/3.))
    return np.stack((x * .210 * shoulder * h, y * .135 * shoulder * h,
                     -.65 * (area(q, 0., .78) - area(q, 4.8, 6.3)) * v), axis=-1)


def numerics():
    q = np.linspace(0., 13., 1301)[None, :]
    f = np.r_[3770., np.linspace(START, END, 1781), 9564.][:, None]
    sc, st = (weight(q, f, k) for k in ("Spread", "Settle"))
    assert np.all(sc[0] == 0.) and np.all(st[0] == 0.)
    assert np.all(sc[-1] == 1.) and np.all(st[-1] == 1.)
    assert np.all(np.diff(sc, axis=0) >= 0.) and np.all(np.diff(st, axis=0) >= 0.)
    assert np.all(sc >= st)
    d = -.65 * (area(q, 0., .78) - area(q, 4.8, 6.3))
    minimum = float(np.min(np.diff(q + COLLAR + d * st, axis=1) / .01))
    assert minimum >= .35 - 1.e-9
    a = {k: weight(np.array(ZONES), MID, k).tolist() for k in WINDOWS}
    assert a["Spread"][0] - a["Spread"][1] > .55
    assert a["Settle"][0] - a["Settle"][1] > .35
    return {"frame_height_samples": int(sc.size), "min_vertical_local_scale": minimum,
            "f6250_weights_lower_upper": a}


def profile_targets(scene, group):
    return sorted((o for o in scene.objects if o.modifiers.get(MODIFIER)
                   and o.modifiers[MODIFIER].node_group == group), key=lambda o: o.name)


def install(group):
    import bpy

    n, link = group.nodes, group.links.new
    old, q = n[PRIOR], n["Only above the soil collar"]
    if LABEL in n or any(len(n[target].inputs[1].links) != 1
                         or n[target].inputs[1].links[0].from_node != old
                         for target in PORTS.values()):
        raise ValueError("profile clock no longer matches the unedited R9 graph")
    panel = n.new("NodeFrame")
    panel.name = panel.label = LABEL
    panel.location = (-1850., -1150.)

    def put(value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            link(value, socket)
        else:
            socket.default_value = value

    def make(kind, label, x, y):
        node = n.new(kind)
        node.name = node.label = label
        node.parent, node.location = panel, (x, y)
        return node

    def mapping(value, a, b, label, x, y):
        node = make("ShaderNodeMapRange", label, x, y)
        node.data_type, node.interpolation_type, node.clamp = "FLOAT", "SMOOTHSTEP", True
        for socket, v in (("Value", value), ("From Min", a), ("From Max", b),
                          ("To Min", 0.), ("To Max", 1.)):
            put(v, node.inputs[socket])
        return node.outputs["Result"]

    def boundary(lo, hi, h, label, y):
        node = make("ShaderNodeMath", label, 250, y)
        node.operation = "MULTIPLY_ADD"
        for socket, v in zip(node.inputs, (h, hi-lo, lo)):
            put(v, socket)
        return node.outputs["Value"]

    h = mapping(q.outputs[0], *ZONES, "R10 | shared lower-to-upper transition", 0, 0)
    frame = n["Original phenology clock"].outputs["Frame"]
    for row, (key, (lower, upper)) in enumerate(WINDOWS.items()):
        y = -450 * row
        a = boundary(lower[0], upper[0], h, f"R10 | {key} start by height", y)
        b = boundary(lower[1], upper[1], h, f"R10 | {key} finish by height", y-205)
        put(mapping(frame, a, b, f"R10 | {key} succession", 510, y), n[PORTS[key]].inputs[1])
    if old.outputs["Result"].is_linked:
        raise ValueError("original R9 clock unexpectedly still contributes")
    # The old clock remains in the graph, deliberately unlinked, as an editable fallback.


def xyz(mesh):
    raw = np.empty(3 * len(mesh.vertices), dtype="<f4")
    mesh.vertices.foreach_get("co", raw)
    return raw.reshape(-1, 3)


def freeze(scene, frame, targets, full=False):
    import bpy

    scene.frame_set(frame)
    deps = bpy.context.evaluated_depsgraph_get()
    rows, organs = {}, {}
    for o in targets:
        e = o.evaluated_get(deps)
        mat = np.asarray(e.matrix_world, dtype=np.float64)
        raw = xyz(e.data)
        top = len(e.data.edges), len(e.data.polygons), len(e.data.loops)
        rows[o.name] = (raw @ mat[:3, :3].T + mat[:3, 3],
                        (top, bool(e.hide_render), bool(e.hide_viewport), mat.tobytes()))
    for it in deps.object_instances:
        if not it.is_instance:
            continue
        k = it.parent.original.name, it.object.original.name, tuple(it.persistent_id)
        if k in organs:
            raise ValueError("duplicate organ identity")
        organs[k] = np.asarray(it.matrix_world, dtype="<f4").copy()
    camera = scene.camera.evaluated_get(deps)
    cam = (camera.name, tuple(tuple(r) for r in camera.matrix_world),
           camera.data.type, camera.data.lens, camera.data.ortho_scale,
           camera.data.shift_x, camera.data.shift_y, scene.render.resolution_x,
           scene.render.resolution_y, scene.render.resolution_percentage)
    render = scene.render
    vf = camera.calc_matrix_camera(deps, x=render.resolution_x, y=render.resolution_y,
                                   scale_x=render.pixel_aspect_x, scale_y=render.pixel_aspect_y)
    camera_clip = tuple(tuple(row) for row in (vf @ camera.matrix_world.inverted()))
    cam += (camera_clip,)
    birds = {}
    for o in scene.objects:
        if o.get("Magnolia R9 ambient avifauna part") == "rig" and o.type == "ARMATURE":
            e = o.evaluated_get(deps)
            birds[o.name] = (tuple(tuple(r) for r in e.matrix_world),
                              e.hide_viewport, e.hide_render,
                              [np.asarray(b.matrix).tobytes() for b in e.pose.bones])
    if len(birds) != 1:
        raise ValueError("the form must retain its exact one native ambient bird rig")
    if full:
        return rows, organs, cam, birds
    digest = hashlib.sha256()
    for k, (v,m) in rows.items():
        digest.update(k.encode() + v.tobytes() + repr(m).encode())
    for k, v in sorted(organs.items()):
        digest.update(repr(k).encode() + v.tobytes())
    return digest.hexdigest(), cam, birds


def verify_mid(raw, prior, after, targets):
    rows0, organs0, _, _ = raw
    rows1, organs1, cam1, birds1 = prior
    rows2, organs2, cam2, birds2 = after
    assert cam1 == cam2 and cam2[0] == PROFILE_CAMERA
    assert birds1 == birds2
    assert rows0.keys() == rows1.keys() == rows2.keys()
    assert organs0.keys() == organs1.keys() == organs2.keys()
    axis_names = {o.name for o in targets if o.get("V67 ID")}
    moved, collar, max_geo, max_org, max_old = 0, 0, 0., 0., 0.
    visible_wood = [[], []]
    source_heights = []
    low = [o.name for o in targets if o.get("V67 ID") == LOWER_SCAFFOLD_ID and o.get("support") == "trunk"]
    assert len(low)==1, low
    low_name = low[0]
    low_seat = None
    for name, (p,m) in rows0.items():
        old, om = rows1[name]
        new, nm = rows2[name]
        assert m == om == nm and p.shape == old.shape == new.shape, name
        if not len(p):
            continue
        if m[0] == (0, 0, 0) and name.endswith(("Falling tepals • spring",
                                              "First fallen tepals", "Outermost tepals")):
            assert np.array_equal(old, new), name
            continue
        max_old = max(max_old, float(np.max(np.abs(old - (p + offset(p,MID,old=True))))))
        max_geo = max(max_geo, float(np.max(np.abs(new - (p + offset(p,MID))))))
        under = p[:,2] <= COLLAR
        assert np.array_equal(old[under],new[under]), name
        collar += np.count_nonzero(under)
        moved += np.count_nonzero(np.any(old != new, axis=1))
        if name in axis_names and not m[1]:
            visible_wood[0].append(old)
            visible_wood[1].append(new)
            source_heights.append(p[:,2])
            if name == low_name:
                low_seat = (p[:16].mean(axis=0), old[:16].mean(axis=0), new[:16].mean(axis=0))
    for k, a in organs0.items():
        b, c = organs1[k], organs2[k]
        assert np.array_equal(a[:,:3], b[:,:3]) and np.array_equal(b[:,:3], c[:,:3]), k
        p = a[:3,3].astype(float)
        wanted = p + offset(p,MID) if k[0] in rows0 else p
        max_org = max(max_org, float(np.max(np.abs(c[:3,3]-wanted))))
    p1,p2 = (np.concatenate(rows) for rows in visible_wood)
    z=np.concatenate(source_heights)
    band = (z > 4.50) & (z < 6.70)
    assert low_seat is not None, low_name
    raw_seat, old_seat, new_seat = low_seat
    assert 4.50 < raw_seat[2] < 6.70 and .45 < old_seat[2] - new_seat[2] < .75, low_seat
    mat = np.asarray(cam1[-1], dtype=float)
    projected = []
    for seat in (old_seat,new_seat):
        clip = mat[:,:3] @ seat + mat[:,3]
        assert clip[3] > 0. and np.max(np.abs(clip[:2]/clip[3])) < 1., clip
        px,py = clip[:2]/clip[3]
        projected.append([(px+1.)*cam1[7]/2.,(1.-py)*cam1[8]/2.])
    assert projected[1][1] > projected[0][1] + 35., projected
    width = (float(np.ptp(p1[band,0])), float(np.ptp(p2[band,0])))
    assert max(max_geo,max_org,max_old) < 3.e-5 and moved > 10000 and collar > 0
    assert width[1] > width[0] * 1.02, width
    return {"world_vertices_changed": int(moved), "exact_collar_samples": int(collar),
            "native_organ_instances": len(organs2), "origins_same_roster_and_orientation": True,
            "max_candidate_geometry_error_m": max_geo, "max_baseline_geometry_error_m": max_old,
            "max_native_organ_error_m": max_org, "profile_camera_settings_unchanged": cam1[0],
            "matched_lower_wood_span_before_after_m": width,
            "matched_band_native_unwarped_z_range_m": [4.50,6.70],
            "visible_lower_direct_scaffold_witness": {
                "id": LOWER_SCAFFOLD_ID, "name": low_name,
                "native_unwarped_first_ring_center_world_m": raw_seat.tolist(),
                "before_after_first_ring_center_world_m": [old_seat.tolist(),new_seat.tolist()],
                "before_after_first_ring_center_native_camera_px": projected},
            "whole_wood_span_before_after_m": [np.ptp(p,axis=0).tolist() for p in (p1,p2)]}


def main():
    import bpy

    args = argparse.ArgumentParser()
    args.add_argument("--audit", action="store_true")
    args.add_argument("--save", type=Path)
    opt = args.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    original = Path(bpy.data.filepath).resolve(strict=True)
    if not opt.audit or bpy.app.version[:3] != (4,3,2):
        raise ValueError("use Blender 4.3.2 with --audit")
    if original.stat().st_size != PARENT_BYTES:
        raise ValueError("wrong R9 input byte count")
    with original.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest() != PARENT_SHA:
            raise ValueError("wrong R9 input SHA-256")
    if opt.save and (opt.save.exists() or original == opt.save.resolve() or opt.save.suffix != ".blend"):
        raise ValueError("choose a nonexistent separate .blend for the editable output")
    scene = bpy.data.scenes[PROFILE_SCENE]
    orchard = bpy.data.scenes["01 • Magnolia | Orchard"]
    g = bpy.data.node_groups[GROUP]
    assert g.users == 1033 and len(g.nodes) > 30
    targets = profile_targets(scene,g)
    assert len(targets) == 1033 and all(set(o.users_scene)=={scene} for o in targets)
    result = {"schema":"anuxeve.magnolia-r10-profile-succession.v1", "engine":bpy.app.version_string,
              "parent_sha256":PARENT_SHA, "parent_bytes":PARENT_BYTES, "numerics":numerics(),
              "profile_objects":len(targets)}
    def untouched_orchard():
        og = bpy.data.node_groups["R9 Magnolia | orchard | protected collar"]
        objects = profile_targets(orchard,og)
        assert len(objects)==1034
        return (tuple((o.name,o.data.name,o.modifiers[MODIFIER].show_render,o.modifiers[MODIFIER].show_viewport)
                      for o in objects), tuple((n.name,n.bl_idname) for n in og.nodes),
                tuple((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)
                      for l in og.links), tuple((m.name,m.frame) for m in orchard.timeline_markers),
                orchard.camera.name)
    prior_scene = bpy.context.window.scene
    scene_frames = {s: (s.frame_current,s.frame_subframe) for s in (scene,orchard)}
    try:
        orch = untouched_orchard()
        bpy.context.window.scene = scene
        hold_frames = (1258,9564)
        print("MAGNOLIA AUDIT: pre-edit f6250",flush=True)
        prior = freeze(scene,MID,targets,full=True)
        endpoints = {f:freeze(scene,f,targets) for f in hold_frames}
        print("MAGNOLIA AUDIT: protected endpoints sampled",flush=True)
        try:
            for o in targets:
                o.modifiers[MODIFIER].show_viewport = False
            raw = freeze(scene,MID,targets,full=True)
        finally:
            for o in targets:
                o.modifiers[MODIFIER].show_viewport = True
        print("MAGNOLIA AUDIT: unwarped native f6250 sampled",flush=True)
        install(g)
        after = freeze(scene,MID,targets,full=True)
        result["f6250"] = verify_mid(raw,prior,after,targets)
        for f in hold_frames:
            captured = freeze(scene,f,targets)
            if captured != endpoints[f]:
                raise ValueError(f"protected age endpoint changed at f{f}")
        result["unchanged_exact_profile_frames"] = list(hold_frames)
        assert untouched_orchard() == orch
        result["unchanged_orchard_graph_camera_timeline_and_1034_source_roster"] = True
    finally:
        f,sf = scene_frames[scene]
        bpy.context.window.scene = scene
        scene.frame_set(f,subframe=sf)
        bpy.context.window.scene=prior_scene
    if opt.save is not None:
        bpy.context.preferences.filepaths.save_version = 0
        if bpy.ops.wm.save_as_mainfile(filepath=str(opt.save.resolve()), copy=True, compress=True) != {"FINISHED"}:
            raise ValueError("candidate save did not finish")
        result["saved_candidate_bytes"]=opt.save.stat().st_size
        with opt.save.open("rb") as f:
            result["saved_candidate_sha256"]=hashlib.file_digest(f,"sha256").hexdigest()
    print("MAGNOLIA R10 PROFILE "+json.dumps(result,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
