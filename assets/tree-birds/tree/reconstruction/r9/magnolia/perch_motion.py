"""Use the existing ordinary chaffinch on one measured adult winter branch.
Designed as a scene authoring step after the Magnolia crown field is installed.
No output/save here. Absence is required when no common suitable mount persists.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("magnolia_perch_fit", Path(__file__).with_name("perch_fit.py"))
fit = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = fit
spec.loader.exec_module(fit)

PROBE = 9564
FRAMES = (9552, 9556, 9560, 9564, 9568, 9572, 9576, 9580)
MIN_UP = math.cos(math.radians(12.))
ROLE = "Magnolia R9 ambient avifauna part"
BANK_ID = "anuxeve.avifauna.ordinary.v1"


def recompute(obj, locator, deps):
    e = obj.evaluated_get(deps)
    n = fit.SIDES[obj["branch order"]]
    if e.hide_render or len(e.data.vertices) != len(obj.data.vertices) or len(e.data.vertices) % n:
        return None
    a = np.empty(len(e.data.vertices)*3, np.float32)
    e.data.vertices.foreach_get("co", a)
    mat = np.asarray(e.matrix_world, np.float64)
    world = a.reshape(-1,3).astype(float) @ mat[:3,:3].T + mat[:3,3]
    rings = world.reshape(-1,n,3).mean(axis=1)
    bvh = BVHTree.FromPolygons([Vector(v) for v in world], [tuple(p.vertices) for p in e.data.polygons])
    def cast(origin, direction, reach, _):
        hit, normal, _, _ = bvh.ray_cast(Vector(origin), Vector(direction), reach)
        return np.asarray(hit) if hit is not None and normal is not None and normal.dot(Vector(-direction)) >= .70 else None
    return fit.fit_segment(rings, locator.ring, locator.u, locator.branch_id, cast)


def trajectory(scene):
    choices = [m for m,_ in fit.available(scene, PROBE)][:20]
    objects = {o["V67 ID"]:o for o in scene.objects if o.get("V67 ID")}
    samples = {(m.branch_id, m.ring, m.u):[] for m in choices}
    for f in FRAMES:
        if not samples:
            return []
        scene.frame_set(f)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for m in choices:
            key = (m.branch_id,m.ring,m.u)
            if key not in samples:
                continue
            tracked = recompute(objects[m.branch_id], m, dg)
            if tracked is None or np.dot(m.tangent,tracked.tangent) < MIN_UP:
                samples.pop(key)
            else:
                samples[key].append((f,tracked))
    return next(iter(samples.values()), [])


def idle_nla(obj, start, *, require):
    ad = getattr(obj,"animation_data",None)
    if ad is None:
        if require:
            raise ValueError("authored perch_idle actions must be present")
        return 0.
    slots = [(tr,st) for tr in ad.nla_tracks for st in tr.strips
             if st.action and "perch_idle" in (tr.name + " " + st.name + " " + st.action.name).lower()]
    if not slots and not require:
        return 0.
    if len(slots) != 1:
        raise ValueError(f"{obj.name}: expected one authored idle track, got {len(slots)}")
    _, st = slots[0]
    action, begin, end = st.action, st.action_frame_start, st.action_frame_end
    slot = getattr(st,"action_slot",None)
    ad.action = None
    ad.use_nla = True
    for tr in ad.nla_tracks:
        tr.mute = True
    active = ad.nla_tracks.new()
    active.name = "Adult winter • authored Perch Idle"
    clip = active.strips.new("Perch Idle",start,action)
    if slot is not None:
        clip.action_slot = slot
    clip.action_frame_start, clip.action_frame_end = begin, end
    clip.blend_type, clip.extrapolation = "REPLACE","NOTHING"
    clip.influence = 1.
    return float(end-begin)


def add(scene, asset):
    prior = bpy.context.window.scene
    initial, subframe = scene.frame_current, scene.frame_subframe
    bpy.context.window.scene = scene
    try:
        plan = trajectory(scene)
        if not plan:
            return {"scene":scene.name,"placed_birds":0,"status":"no verified two-foot winter mount"}
        asset = Path(asset)
        if not asset.is_file():
            raise ValueError("use the exact ordinary canopy asset from the pinned tree repo")
        with asset.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest() != fit.BANK_SHA256:
                raise ValueError("unverified bird bytes")
        present = set(bpy.data.objects)
        if bpy.ops.import_scene.gltf(filepath=str(asset),import_pack_images=True) != {"FINISHED"}:
            raise RuntimeError("native rig import failed")
        imported = set(bpy.data.objects)-present
        rig, = [o for o in imported if o.type=="ARMATURE"]
        meshes = [o for o in imported if o.type=="MESH" and o.data.shape_keys and o.find_armature()==rig]
        payload = {rig, *meshes}
        for o in list(payload):
            parent = o.parent
            while parent in imported and parent not in payload:
                if parent.type not in {"EMPTY","ARMATURE"}:
                    raise ValueError("unrecognized imported parent geometry")
                payload.add(parent)
                parent = parent.parent
        for o in imported - payload:
            if o.type == "EMPTY" and o.name.split(".")[0] == "EditableBird":
                payload.add(o)
        # Blender's glTF importer creates its own unmounted Icosphere bone-widget.
        # Never link that helper or any unrelated import into the visible art.
        widgets = {bone.custom_shape for bone in rig.pose.bones if bone.custom_shape}
        for o in imported - payload:
            if o not in widgets:
                raise ValueError(f"unrecognized object imported with chaffinch: {o.name}")
            for cc in list(o.users_collection):
                cc.objects.unlink(o)
        added = sorted(payload,key=lambda o:o.name)
        if not meshes or not {"Mount","Foot.L","Foot.R","Head"} <= {b.name for b in rig.data.bones}:
            raise ValueError("existing native rig or grip mesh missing")
        collection = bpy.data.collections.new("R9 • Quiet Winter Visitor")
        scene.collection.children.link(collection)
        root = bpy.data.objects.new("Perch • " + plan[0][1].branch_id,None)
        collection.objects.link(root)
        root.rotation_mode = "QUATERNION"
        root.empty_display_size = .02
        root["asset"] = BANK_ID
        root["glb_sha256"] = fit.BANK_SHA256
        root[ROLE] = "mount root"
        root["grip_narrow"] = root["grip_wide"] = 0.
        root["art_body_length_m"] = fit.BODY_LENGTH
        root["native_branch"] = plan[0][1].branch_id
        root["native_ring"] = plan[0][1].ring
        root["native_ring_fraction"] = plan[0][1].u
        # Link all descendants without replacing any flower, leaf, camera or spotlight.
        for o in added:
            o[ROLE] = "rig" if o == rig else "skin" if o in meshes else "rig part"
            for old in list(o.users_collection):
                old.objects.unlink(o)
            collection.objects.link(o)
        for o in added:
            if o.parent not in added:
                world = o.matrix_world.copy()
                o.parent = root
                o.matrix_world = world
        # The importer leaves the arrive action active. Idle does not key the
        # Mount translation or several toes: clear stale pose channels first.
        for owner in (rig, *(o.data.shape_keys for o in meshes)):
            if owner.animation_data:
                owner.animation_data.action = None
                for tr in owner.animation_data.nla_tracks:
                    tr.mute = True
        for bone in rig.pose.bones:
            bone.matrix_basis = Matrix.Identity(4)
        for o in meshes:
            for key in list(o.data.shape_keys.key_blocks)[1:]:
                key.value = 0.
        bpy.context.view_layer.update()
        enough = idle_nla(rig,FRAMES[0],require=True)
        for o in meshes:
            if idle_nla(o.data.shape_keys,FRAMES[0],require=True) < FRAMES[-1]-FRAMES[0]:
                raise ValueError("authored morph idle interval too short")
            for name in ("grip_narrow","grip_wide"):
                key = o.data.shape_keys.key_blocks.get(name)
                if key is None:
                    raise ValueError(f"missing measured grip morph {name}")
                # Perch idle has closed planted toes. Grip stays independent of
                # breathing, blinks and head motion in the old idle animation.
                drv = key.driver_add("value").driver
                drv.type = "AVERAGE"
                var = drv.variables.new()
                var.type = "SINGLE_PROP"
                var.targets[0].id = root
                var.targets[0].data_path = '["'+name+'"]'
        if enough < FRAMES[-1]-FRAMES[0]:
            raise ValueError("authored body idle interval too short")
        last = None
        for f,m in plan:
            root.location = tuple(m.origin)
            q = Matrix(m.blender_basis().tolist()).to_quaternion()
            if last is not None and q.dot(last) < 0.:
                q.negate()
            root.rotation_quaternion = q
            last = q.copy()
            root["grip_narrow"],root["grip_wide"] = map(float,m.grip_correction())
            for key in ("location","rotation_quaternion",'["grip_narrow"]','["grip_wide"]'):
                root.keyframe_insert(key,frame=f)
        for fc in root.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
        for o in meshes:
            for frame,on in ((scene.frame_start,False),(FRAMES[0]-1,False),
                             (FRAMES[0],True),(FRAMES[-1],True),(FRAMES[-1]+1,False)):
                o.hide_render = o.hide_viewport = not on
                o.keyframe_insert("hide_render",frame=frame)
                o.keyframe_insert("hide_viewport",frame=frame)
            for fc in o.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT"
        # Proof reads the mounted custom-root transform and the actual rig,
        # not merely intended source values. No claim of all interpolated frames.
        for f,m in plan:
            scene.frame_set(f)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            rt = root.evaluated_get(dg)
            r = rig.evaluated_get(dg)
            feet = [r.matrix_world @ r.pose.bones[name].head for name in ("Foot.L","Foot.R")]
            if (np.max(np.abs(np.asarray(rt.matrix_world.translation)-m.origin))>1.0e-6 or
                abs((feet[0]-feet[1]).length-fit.FOOT_SPACING)>0.001 or
                any((feet[k]-Vector(m.points[1-k])).length>.003 for k in (0,1))):
                raise ValueError(f"mounted rig failed physical foot-seat check at frame {f}: root {list(rt.matrix_world.translation)}, expected {m.origin.tolist()}, feet {[list(x) for x in feet]}, seats {[p.tolist() for p in m.points]}")
        return {"scene":scene.name,"placed_birds":1,"asset":root["asset"],"glb_sha256":fit.BANK_SHA256,
                "body_length_m":fit.BODY_LENGTH,"rig_bones":len(rig.data.bones),
                "branch_id":plan[0][1].branch_id,"motions":"authored ambient perch_idle only",
                "native_fit_frames":[f for f,_ in plan],"grip_radius_m":[min(m.radius for _,m in plan),max(m.radius for _,m in plan)],
                "max_shared_radius_difference_m":max(m.gap for _,m in plan)}
    finally:
        scene.frame_set(initial,subframe=subframe)
        bpy.context.window.scene = prior


def author_combined():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bank", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.output and (args.output.exists() or args.output.suffix != ".blend"):
        raise ValueError("choose a new .blend output")
    sibling = Path(__file__).with_name("open_dome.py")
    loader = importlib.util.spec_from_file_location("magnolia_open_dome",sibling)
    crown = importlib.util.module_from_spec(loader)
    sys.modules[loader.name] = crown
    loader.loader.exec_module(crown)
    argv = sys.argv
    try:
        sys.argv = [argv[0],"--","--audit"]
        crown.main()
    finally:
        sys.argv = argv
    records = []
    for tag,*_ in crown.SCOPES:
        scene, = [s for s in bpy.data.scenes if s.name.startswith(tag+" ")]
        records.append(add(scene,args.bank))
    count = sum(row["placed_birds"] for row in records)
    print("MAGNOLIA R9 BIRD AUTHOR " + json.dumps(
        {"placed":count,"scenes":records,"art_only":True},sort_keys=True),flush=True)
    if args.output:
        if count == 0:
            raise ValueError("no mounted bird passed the sampled gate; do not label output a combined master")
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),copy=True,compress=True)


if __name__ == "__main__":
    author_combined()
