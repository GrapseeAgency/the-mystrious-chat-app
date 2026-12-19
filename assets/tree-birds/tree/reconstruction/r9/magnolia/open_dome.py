"""Apply the already checkpointed Open Dome field to the exact saved Magnolia R8 rig.

blender --background --factory-startup --disable-autoexec R8.blend --python-exit-code 7 \
  --python open_dome.py -- [--audit] [--output /new/open-dome.blend]

No writes unless --output is supplied. Saving also requires --audit.
The matched samples use the inherited cameras and timeline.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
path = Path(__file__).resolve().with_name("crown_field.py")
spec = importlib.util.spec_from_file_location("magnolia_r9_crown_field", path)
field = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = field
spec.loader.exec_module(field)

R8_SHA = "1c4ca946f932984fe4e20cd65811831641d342ccf759ccd3c99b7858c38d88ed"
CORE = ("Leaf • living calendar", "Flower • before leaves", "Bud • winter casing", "Falling tepals • spring")
SHARED = ("Spur wood", "Side flowers", "Spur casings", "Soft terminal leaves", "Feather shoots",
          "Nursery flush", "Young tips", "Early cups", "First fallen tepals", "Fruit set",
          "Circlet • stipule rings and leaf scars", "Healing • early wood")
SCOPES = (("01", "", "Field / ", "orchard"), ("04", "P / ", "Profile / ", "profile"))
FRAMES = (1222, 1258, 3770, 5200, 9564, 9614, 9772, 9893)
CONTACT_ROLE = "R9 Magnolia | inherited pre-overlay contact"
MATURE = 9564


def xyz(rows):
    result = np.empty(len(rows) * 3, dtype="<f4")
    rows.foreach_get("co", result)
    return result.reshape(-1, 3)


def enroll(scene, lead, field_prefix):
    axes = [o for o in scene.objects if o.get("V67 ID")]
    if len(axes) != 1016 or len({o["V67 ID"] for o in axes}) != 1016:
        raise ValueError(f"{scene.name}: changed V67 tree registry")
    names = [lead + x for x in CORE] + [field_prefix + x for x in SHARED] + ["Healed • " + lead + "trunk"]
    if field_prefix == "Field / ":
        names.append("Field / Outermost tepals")
    targets = sorted(axes + [scene.objects[name] for name in names], key=lambda o: o.name)
    for o in targets:
        if o.type != "MESH" or set(o.users_scene) != {scene} or o.modifiers.get(field.MODIFIER):
            raise ValueError(f"{scene.name}: unexpected modifier target {o.name}")
    return targets


def isolate_inherited_contacts(scene, targets):
    """Axil queries live bough geometry. Keep that original input pre-overlay."""
    trunk, = [o for o in targets if o.get("V67 ID") == "trunk"]
    axil = trunk.modifiers["Axil • bearing the weight"]
    old = axil.node_group
    copy = old.copy()
    copy.name = old.name + " | original-side contact inputs"
    if old.animation_data and copy.animation_data.action != old.animation_data.action:
        raise ValueError("existing per-season joint action changed")
    collection = bpy.data.collections.new("R9 | inherited fork input (hidden)")
    scene.collection.children.link(collection)
    count = 0
    for n in copy.nodes:
        if n.bl_idname != "GeometryNodeObjectInfo" or not n.name.endswith(" / after pressure"):
            continue
        arm = n.inputs["Object"].default_value
        if arm not in targets or arm.get("support") != "trunk":
            raise ValueError(f"unexpected live joint target: {n.name}")
        proxy = arm.copy()
        proxy.name = "R9 input | " + arm.name
        proxy[CONTACT_ROLE] = arm.name
        if proxy.get("V67 ID"):
            del proxy["V67 ID"]
        # The inherited object action only gates drawing of the original
        # bough. Copying it would animate both flags back to false and expose
        # a duplicate crown, including immediately after saving and reopening.
        # Keep the editable shared Mesh/Key geometry and its growth animation;
        # discard only the copied object's proven visibility-only action.
        animation = proxy.animation_data
        if (animation is None or animation.action is None or animation.drivers
                or animation.nla_tracks or
                {(f.data_path, f.array_index) for f in animation.action.fcurves}
                != {("hide_render", 0), ("hide_viewport", 0)}
                or len(animation.action.fcurves) != 2):
            raise ValueError(f"unexpected source contact animation: {arm.name}")
        proxy.animation_data_clear()
        proxy.hide_render = proxy.hide_viewport = True
        proxy.display_type = "WIRE"
        overlay = proxy.modifiers.get(field.MODIFIER)
        if overlay is not None:
            proxy.modifiers.remove(overlay)
        collection.objects.link(proxy)
        n.inputs["Object"].default_value = proxy
        if proxy.data != arm.data:
            raise ValueError("linked pre-overlay contact must not rewrite R8 cages")
        count += 1
    if count != 10:
        raise ValueError(f"expected ten preserved native support arms, got {count}")
    axil.node_group = copy
    return count


def native_source_signature(scene):
    # Exclude existing modifier results; these are the actual editable R8 cage
    # coordinates, including all underlying 398 tapered twig mesh/key edits.
    h = hashlib.sha256()
    for o in sorted(scene.objects, key=lambda o: o.name):
        if o.type != "MESH" or o.get(CONTACT_ROLE):
            continue
        m = o.data
        h.update(o.name.encode() + b"\0" + m.name.encode() + b"\0")
        h.update(xyz(m.vertices).tobytes())
        if m.shape_keys:
            for key in m.shape_keys.key_blocks:
                h.update(key.name.encode() + b"\0")
                h.update(xyz(key.data).tobytes())
    return h.hexdigest()


def snapshot(scene, targets, f):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    rows, held, instances, registered_axes = {}, {}, {}, []
    wanted = {o.name for o in targets}
    for o in targets:
        e = o.evaluated_get(deps)
        mat = np.asarray(e.matrix_world, dtype=np.float64)
        if not np.isfinite(mat).all() or abs(np.linalg.det(mat[:3,:3])) < 1.e-9:
            raise ValueError(f"{scene.name} f{f}: unverified local/world transform on {o.name}")
        raw = xyz(e.data.vertices)
        coords = raw @ mat[:3,:3].T + mat[:3,3]
        rows[o.name] = (coords, bool(e.hide_render), mat.tobytes(),
                        (len(e.data.edges), len(e.data.polygons), len(e.data.loops)))
        if o.get("V67 ID") and len(coords) and not e.hide_render:
            registered_axes.append(coords)
    for o in scene.objects:
        if o.name in wanted:
            continue
        if o.type == "CAMERA":
            e = o.evaluated_get(deps)
            a = e.data
            held[o.name] = (np.asarray(e.matrix_world, "<f4").tobytes(),
                            a.type, a.lens, a.ortho_scale, a.shift_x, a.shift_y)
        elif any(x in o.name for x in ("Root flare", "First Wood", "Afterlight", "floor", "Hummocks")):
            e = o.evaluated_get(deps)
            visibility = (bool(e.hide_render), bool(e.hide_viewport))
            # The original Afterlight author keyed these separate first-year
            # settled objects off entirely after retirement. Blender can return
            # their stale final visible eval data if they were previously seen
            # in the same edit session. Prove the exact off flags, and audit
            # their live geometry at its original active f1258 instead.
            if (" · Afterlight / settled blade " in o.name and o.get("Afterlight source object") and
                visibility == (True, True) and not o.visible_get(view_layer=bpy.context.view_layer)):
                held[o.name] = ("retired-original-Afterlight", visibility,
                                str(o["Afterlight source object"]))
            else:
                # Layer membership can lag when an excluded object becomes
                # enabled on the first sampled frame. The evaluated mesh,
                # transform and both actual animated flags are still checked.
                held[o.name] = (visibility, np.asarray(e.matrix_world, "<f4").tobytes(),
                                xyz(e.data.vertices).tobytes() if e.type == "MESH" else b"")
    for it in deps.object_instances:
        if not it.is_instance:
            continue
        parent = it.parent.original.name
        name = it.object.original.name
        key = (parent, name, tuple(it.persistent_id))
        matrix = np.asarray(it.matrix_world, "<f4").copy()
        if key in instances:
            raise ValueError(f"ambiguous evaluated instance identity: {key}")
        instances[key] = matrix
    if not registered_axes:
        extent = None
    else:
        all_points = np.concatenate(registered_axes)
        extent = (all_points.min(axis=0).astype(float), all_points.max(axis=0).astype(float))
    return rows, held, instances, extent


def compare(scene, targets, parameters, f, original=None):
    for o in targets:
        o.modifiers[field.MODIFIER].show_viewport = False
    base, held, instances, extent = snapshot(scene, targets, f)
    if original is not None:
        baseline, held0, instances0, _ = original
        if held != held0 or instances.keys() != instances0.keys() or base.keys() != baseline.keys():
            raise ValueError(f"{scene.name}: hidden references changed the inherited topology")
        if not all(np.array_equal(instances[k], instances0[k]) for k in instances):
            raise ValueError(f"{scene.name}: hidden references changed inherited organ instances")
        for k in base:
            if base[k][1:] != baseline[k][1:] or not np.array_equal(base[k][0], baseline[k][0]):
                raise ValueError(f"{scene.name}: hidden references changed inherited mesh {k}")
    for o in targets:
        o.modifiers[field.MODIFIER].show_viewport = True
    changed, held2, instances2, extent2 = snapshot(scene, targets, f)
    if held != held2 or instances.keys() != instances2.keys():
        raise ValueError(f"{scene.name} f{f}: donor roster, ground, camera or other protected data changed")
    max_error = 0.
    max_organ_error = 0.
    moved_vertices = 0
    moved_organs = 0
    for name, (points, hide, transform, topology) in base.items():
        new, hide2, transform2, topology2 = changed[name]
        if points.shape != new.shape or hide != hide2 or transform != transform2 or topology != topology2:
            raise ValueError(f"{scene.name} f{f}: inherited topology/visibility changed at {name}")
        if not len(points):
            continue
        # Blender can expose the underlying loose carrier mesh when a seasonal
        # "Tepals in flight" rig has no mesh surface, even though its real
        # renderable output is only instances. Verify carrier identity and
        # compare all actual incoming organ instances separately below.
        if topology == (0, 0, 0) and name.endswith(("Falling tepals • spring", "First fallen tepals", "Outermost tepals")):
            if not np.array_equal(points, new):
                raise ValueError(f"{scene.name} f{f}: invisible native carrier cage changed: {name}")
            continue
        expected = points + field.displacement(points, f, parameters)
        # Parent-object fields should not be evaluated twice through old object-reference nodes.
        err = float(np.max(np.abs(new - expected)))
        if err > 3.0e-5 or ((f <= field.START) and not np.array_equal(points, new)):
            raise ValueError(f"{scene.name} f{f}: off-field wood at {name}: {err:g} m")
        max_error = max(max_error, err)
        moved_vertices += int(np.count_nonzero(np.any(points != new, axis=1)))
    for key, old in instances.items():
        new = instances2[key]
        origin = old[:3, 3]
        expected = origin + field.displacement(origin, f, parameters) if key[0] in base else origin
        err = float(np.max(np.abs(new[:3, 3] - expected)))
        if (err > 3.0e-5 or not np.array_equal(old[:, :3], new[:, :3]) or
            ((key[0] not in base or f <= field.START) and not np.array_equal(old, new))):
            raise ValueError(f"{scene.name} f{f}: organ size/orientation/seat mismatch {key}: {err:g} m")
        max_organ_error = max(max_organ_error, err)
        moved_organs += not np.array_equal(origin, new[:3, 3])
    old_span = None if extent is None else (extent[1] - extent[0]).tolist()
    new_span = None if extent2 is None else (extent2[1] - extent2[0]).tolist()
    if f in (9564, 9614, 9772, 9893) and (old_span is None or new_span is None or
        new_span[2] >= old_span[2] or max(new_span[:2]) <= max(old_span[:2]) or not moved_organs):
        raise ValueError(f"{scene.name} f{f}: lower, wider crown not demonstrated")
    return {"frame": f, "wood_extent_before_after_m": [old_span, new_span],
            "changed_evaluated_vertices": moved_vertices, "shifted_rigid_organs": moved_organs,
            "all_native_instances": len(instances), "max_prediction_error_m": max_error,
            "max_organ_prediction_error_m": max_organ_error}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path)
    p.add_argument("--audit", action="store_true")
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    with Path(bpy.data.filepath).open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != R8_SHA:
            raise ValueError("R8 master fingerprint mismatch")
    if bpy.app.version[:3] != (4, 3, 2):
        raise ValueError("use Blender 4.3.2")
    if args.output is not None and (not args.audit or args.output.exists() or args.output.suffix != ".blend"):
        raise ValueError("saved output needs a new .blend path and passed native audit")
    field.self_test()
    prior = bpy.context.window.scene
    report = {}
    for tag, lead, field_prefix, form in SCOPES:
        scene, = [s for s in bpy.data.scenes if s.name.startswith(tag + " ")]
        frame, subframe = scene.frame_current, scene.frame_subframe
        bpy.context.window.scene = scene
        try:
            targets = enroll(scene, lead, field_prefix)
            base = native_source_signature(scene)
            parameters = field.PROFILES[form]
            original = {f: snapshot(scene, targets, f) for f in (1258, MATURE)} if args.audit else {}
            joints = isolate_inherited_contacts(scene, targets)
            group = field.build(form, parameters)
            for o in targets:
                o.modifiers.new(field.MODIFIER, "NODES").node_group = group
            poses = []
            if args.audit:
                for f in FRAMES:
                    row = compare(scene, targets, parameters, f, original.get(f))
                    poses.append(row)
                    print("MAGNOLIA POSE " + json.dumps({"form": form, **row}, sort_keys=True), flush=True)
            if base != native_source_signature(scene):
                raise ValueError(f"{form}: committed R8 mesh/shape-key geometry was altered")
            o = scene.objects[lead + "trunk-lateSkirtLeft"]
            landmark = xyz(o.data.shape_keys.key_blocks[-1].data)[:16].astype(float).mean(axis=0)
            mat = np.asarray(o.matrix_world, dtype=np.float64)
            landmark = mat[:3,:3] @ landmark + mat[:3,3]
            mapped = landmark + field.displacement(landmark, 9564, parameters)
            report[form] = {"source_geometry_sha256": base,
                "overlay_targets": len(targets), "native_frames": poses,
                "linked_pre_overlay_bearing_arms": joints,
                "major_fork_mature_cage_center_z_before_after_m": [float(landmark[2]), float(mapped[2])]}
        finally:
            scene.frame_set(frame, subframe=subframe)
            bpy.context.window.scene = prior
    print("MAGNOLIA OPEN DOME " + json.dumps({"parent_sha256": R8_SHA,
                "original_r9_recovered": False, "reconstructed": "magnolia", "forms": report}, sort_keys=True), flush=True)
    if args.output is not None:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()), copy=True, compress=True)


if __name__ == "__main__":
    main()
