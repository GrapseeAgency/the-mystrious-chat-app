"""Closed-world independent native reopen of a Magnolia R9 + ambient bird master.

Starts on exact R8. Arguments: fresh retrieved R9 master, exact existing canopy.glb.
Re-import the pinned bank into a temporary scene to compare the raw editable bird
skin, stance bone geometry and named morph keys. No user files are written.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import bpy
from mathutils import Vector
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name,HERE / (name + ".py"))
    x = importlib.util.module_from_spec(spec)
    sys.modules[name] = x
    spec.loader.exec_module(x)
    return x


tree = load("open_dome")
bird = load("perch_motion")
FRAMES = (1222,1258,3770,5200,9564,9614,9772,9893)
HIDDEN = (1222,3770,bird.FRAMES[0]-1,bird.FRAMES[-1]+1,9614,9772,9893)
BONES = {"Mount","Torso","Head","Tail","TailTip","Wing.L","Wrist.L","Foot.L",
         "Wing.R","Wrist.R","Foot.R"}
def pose_names(rig):
    return set(rig.data.bones.keys())


def file_sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def skin_signature(rig,skin):
    if pose_names(rig) != BONES or skin.find_armature() != rig or not skin.data.shape_keys:
        raise ValueError("mismatched bank rig/skin")
    m = skin.data
    h = hashlib.sha256()
    h.update(np.asarray([len(m.vertices),len(m.edges),len(m.polygons),len(m.loops)],"<i8").tobytes())
    h.update(tree.xyz(m.vertices).tobytes())
    for items,key,width in ((m.edges,"vertices",2),(m.loops,"vertex_index",1),(m.polygons,"loop_total",1)):
        a = np.empty(len(items)*width,dtype="<i4")
        items.foreach_get(key,a)
        h.update(a.tobytes())
    morphs = []
    for block in m.shape_keys.key_blocks:
        morphs.append(block.name)
        h.update(block.name.encode()+b"\0"+tree.xyz(block.data).tobytes())
    for bone in sorted(rig.data.bones,key=lambda o:o.name):
        parent = bone.parent.name if bone.parent else ""
        h.update((bone.name+"\0"+parent+"\0").encode())
        h.update(np.asarray(bone.matrix_local,"<f4").tobytes())
    for group in skin.vertex_groups:
        h.update(group.name.encode()+b"\0")
    for vert in m.vertices:
        h.update(np.asarray([j.group for j in vert.groups],"<i4").tobytes())
        h.update(np.asarray([j.weight for j in vert.groups],"<f4").tobytes())
    return {"sha256":h.hexdigest(),"raw_vertices":len(m.vertices),"morph_keys":morphs}


def actual_bank(path):
    if file_sha(path) != bird.fit.BANK_SHA256:
        raise ValueError("wrong reference GLB")
    visible = bpy.context.window.scene
    s = bpy.data.scenes.new("TEMP verification load • exact ordinary chaffinch")
    bpy.context.window.scene = s
    old = set(bpy.data.objects)
    try:
        if bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=True) != {"FINISHED"}:
            raise ValueError("unable to open exact GLB source")
        additions = set(bpy.data.objects)-old
        rig, = [o for o in additions if o.type=="ARMATURE"]
        skin, = [o for o in additions if o.type=="MESH" and o.find_armature()==rig and o.data.shape_keys]
        return skin_signature(rig,skin)
    finally:
        bpy.context.window.scene = visible


def parent_snapshot():
    out = {}
    for tag,lead,prefix,name in tree.SCOPES:
        scene, = [s for s in bpy.data.scenes if s.name.startswith(tag+" ")]
        bpy.context.window.scene = scene
        targets = tree.enroll(scene,lead,prefix)
        out[name] = (set(scene.objects.keys()),tree.native_source_signature(scene),
                     [o.name for o in targets],{f:tree.snapshot(scene,targets,f) for f in FRAMES})
    return out


def verified_contacts(trunk,scene):
    group = trunk.modifiers["Axil • bearing the weight"].node_group
    proxies = set()
    for n in group.nodes:
        if n.bl_idname=="GeometryNodeObjectInfo" and n.name.endswith(" / after pressure"):
            o = n.inputs["Object"].default_value
            key = o.get(tree.CONTACT_ROLE,"")
            if (not key or not o.hide_render or not o.hide_viewport or o.modifiers.get(tree.field.MODIFIER)
                or o.data != scene.objects[key].data):
                raise ValueError("hidden original joint reference drift")
            proxies.add(o.name)
    if len(proxies)!=10:
        raise ValueError("must preserve ten linked bearing inputs")
    return proxies


def descendants(o,root):
    while o is not None:
        if o==root:
            return True
        o=o.parent
    return False


def audit_bird(scene,ambient,signature):
    if not ambient:
        return {"placed":0,"note":"no compatible mounted bird"}
    roots = [o for o in ambient if o.get(bird.ROLE)=="mount root" and o.type=="EMPTY"]
    rigs = [o for o in ambient if o.get(bird.ROLE)=="rig" and o.type=="ARMATURE"]
    skins = [o for o in ambient if o.get(bird.ROLE)=="skin" and o.type=="MESH"]
    parts = [o for o in ambient if o.get(bird.ROLE)=="rig part" and o.type=="EMPTY"
             and o.name.split(".")[0]=="EditableBird"]
    root, = roots; rig, = rigs; skin, = skins
    if len(parts)>1 or set(roots+rigs+skins+parts)!=set(ambient) or any(not descendants(o,root) for o in ambient):
        raise ValueError("unexpected object outside the closed imported bird payload")
    if (root.get("asset")!=bird.BANK_ID or root.get("glb_sha256")!=bird.fit.BANK_SHA256 or
        root.get("art_body_length_m")!=bird.fit.BODY_LENGTH or skin_signature(rig,skin)!=signature):
        raise ValueError("saved bird asset not exact editable source mesh/rig")
    for owner in (rig,skin.data.shape_keys):
        active = [t for t in owner.animation_data.nla_tracks if not t.mute]
        if len(active)!=1 or len(active[0].strips)!=1 or "perch_idle" not in active[0].strips[0].action.name.lower():
            raise ValueError("saved bird must use known authored idle, not pose replacement")
    obj, = [o for o in scene.objects if o.get("V67 ID")==root["native_branch"]]
    locator = SimpleNamespace(ring=int(root["native_ring"]),u=float(root["native_ring_fraction"]),
                              branch_id=str(root["native_branch"]))
    hidden = []
    for f in HIDDEN:
        scene.frame_set(f);bpy.context.view_layer.update()
        ck = skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
        if not (ck.hide_render and ck.hide_viewport):
            raise ValueError(f"bird leaked outside the adult winter window at f{f}")
        hidden.append(f)
    values, head = [], []
    for f in bird.FRAMES:
        scene.frame_set(f);bpy.context.view_layer.update()
        d=bpy.context.evaluated_depsgraph_get()
        m=bird.recompute(obj,locator,d)
        if m is None:
            raise ValueError(f"reopened branch does not fit the stored feet at f{f}")
        r=root.evaluated_get(d);e=rig.evaluated_get(d);sk=skin.evaluated_get(d)
        matrix=np.asarray(r.matrix_world)
        mt=np.asarray(e.pose.bones["Head"].matrix)
        head.append(mt.copy())
        feet=[e.matrix_world@e.pose.bones[name].head for name in ("Foot.L","Foot.R")]
        errors=[(feet[k]-Vector(m.points[1-k])).length for k in (0,1)]
        if (sk.hide_render or sk.hide_viewport or
            not np.allclose(matrix[:3,3],m.origin,atol=1e-6,rtol=0.) or
            not np.allclose(matrix[:3,:3],m.blender_basis(),atol=1e-5,rtol=0.) or
            max(errors)>.003):
            raise ValueError(f"saved bird fit, native scale, rotor or visibility failed f{f}: {errors}")
        values.append({"f":f,"radius_m":m.radius,"two_foot_error_m":errors})
    animated = any(not np.array_equal(mt,head[0]) for mt in head[1:])
    if not animated:
        raise ValueError("saved rig has no evaluated animated perch motion")
    return {"placed":1,"bank_native_signature":signature["sha256"],"branch_id":locator.branch_id,
            "shown_at_fitted_samples":values,"hidden_protected_samples":hidden,"authored_idle_evaluates":animated}


master_arg,bank_arg=sys.argv[sys.argv.index("--")+1:]
p=Path(master_arg).resolve(strict=True)
parent=Path(bpy.data.filepath).resolve(strict=True)
if bpy.app.version[:3]!=(4,3,2) or p==parent or file_sha(parent)!=tree.R8_SHA or file_sha(p)==tree.R8_SHA:
    raise ValueError("use stock Blender with exact R8 as baseline and different saved R9 output")
old=parent_snapshot()
signature=actual_bank(Path(bank_arg))
if bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)!={"FINISHED"} or Path(bpy.data.filepath).resolve()!=p:
    raise ValueError("failed to reopen the independently retrieved exact R9 file")
report={}
for tag,lead,prefix,name in tree.SCOPES:
    s,=[sc for sc in bpy.data.scenes if sc.name.startswith(tag+" ")]
    bpy.context.window.scene=s
    existing,source,names,poses=old[name]
    if not existing.issubset(set(s.objects.keys())):
        raise ValueError(f"{name}: original R8 objects disappeared")
    old_objects=[s.objects[n] for n in existing]
    if any(o.get(bird.ROLE) for o in old_objects) or tree.native_source_signature(SimpleNamespace(objects=old_objects))!=source:
        raise ValueError(f"{name}: original R8 object cage data changed or original was marked as bird")
    targets=sorted((o for o in s.objects if o.modifiers.get(tree.field.MODIFIER)),key=lambda o:o.name)
    if [o.name for o in targets]!=names or not all(o.modifiers[tree.field.MODIFIER].show_render for o in targets):
        raise ValueError("saved crown overlay target roster or visibility changed")
    trunk,=[o for o in targets if o.get("V67 ID")=="trunk"]
    linked=verified_contacts(trunk,s)
    added=set(s.objects.keys())-existing
    if not linked.issubset(added):
        raise ValueError("source object replaced by new contact definition")
    ambient=[s.objects[key] for key in added-linked]
    if any(not o.get(bird.ROLE) for o in ambient):
        raise ValueError("unexpected new object outside explicit joint/avian whitelist")
    native=[tree.compare(s,targets,tree.field.PROFILES[name],f,poses[f]) for f in FRAMES]
    report[name]={"protected_source_signature":source,"original_joint_clones":len(linked),
                  "native_tree_pose_count":len(native),"bird":audit_bird(s,ambient,signature)}
count = sum(row["bird"]["placed"] for row in report.values())
if not count:
    raise ValueError("birdless source is not an integrated bird master")
print("MAGNOLIA R9 FRESH COMBINED " + json.dumps(
    {"parent_sha256":tree.R8_SHA,"output_sha256":file_sha(p),"output_bytes":p.stat().st_size,
     "original_r9_recovered":False,"placed_birds":count,"forms":report},sort_keys=True),flush=True)
