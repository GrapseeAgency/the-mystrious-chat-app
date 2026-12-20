"""Independent Maple R10 grip baseline/candidate audit in Blender 4.3.2.

Blender args after --: baseline|candidate PINNED_R9_FIT.py BASELINE.json
[-- candidate mode only: INPUT_NATIVE_AUTHOR_RECEIPT.json].
Reads only Blender files; capture stdout line MAPLE_R10_AUDIT as a receipt.
"""
import array
import hashlib
import importlib.util
import json
import struct
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

LABEL = "MAPLE_R10_AUDIT "
BASE_BLOB = "4fe8b82a1d05a73c005fd5a5c6dc105a0c36a816"
TOE_COUNT = 16


def check(condition, detail):
    if not condition:
        raise RuntimeError(repr(detail))


def git_blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()


def digest_file(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def stable_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def action_hash(owner):
    a = getattr(owner, "animation_data", None)
    if not a or not a.action:
        return None
    return stable_hash([a.action.name, [
        [cu.data_path, cu.array_index, cu.extrapolation, [
            [tuple(k.co), tuple(k.handle_left), tuple(k.handle_right), k.interpolation,
             k.handle_left_type, k.handle_right_type] for k in cu.keyframe_points]]
        for cu in a.action.fcurves
    ]])


def floats_digest(current, collection, field, count, kind="f"):
    values = array.array(kind, [0])*(len(collection)*count)
    if values:
        collection.foreach_get(field, values)
    if sys.byteorder != "little":
        values.byteswap()
    current.update(struct.pack("<Q", len(values)))
    current.update(memoryview(values).cast("B"))


def mesh_digest(mesh):
    if not mesh:
        return None
    h = hashlib.sha256()
    floats_digest(h, mesh.vertices, "co", 3)
    floats_digest(h, mesh.edges, "vertices", 2, "i")
    floats_digest(h, mesh.loops, "vertex_index", 1, "i")
    floats_digest(h, mesh.polygons, "loop_total", 1, "i")
    floats_digest(h, mesh.polygons, "material_index", 1, "i")
    if mesh.shape_keys:
        h.update((action_hash(mesh.shape_keys) or "").encode())
        for key in mesh.shape_keys.key_blocks:
            h.update(key.name.encode())
            floats_digest(h, key.data, "co", 3)
    h.update(stable_hash([m.name if m else None for m in mesh.materials]).encode())
    return h.hexdigest()


def object_track(obj):
    return [obj.type, obj.parent.name if obj.parent else None, obj.parent_type,
            tuple(obj.parent_vertices), tuple(tuple(r) for r in obj.matrix_basis),
            [m.name if m else None for m in obj.data.materials] if obj.type=="MESH" else [],
            sorted(c.name for c in obj.users_collection if c!=bpy.context.scene.collection or not bpy.context.scene.name.startswith("TEMP Maple R10")), action_hash(obj),
            [(m.type,m.name) for m in obj.modifiers]]


def scene_pose(scene, actors, t):
    scene.frame_set(int(t), subframe=t-int(t))
    dg = bpy.context.evaluated_depsgraph_get()
    pose = [[[float(x) for x in r] for r in o.evaluated_get(dg).matrix_world] for o in actors]
    return dg, pose


def take_site(g, scene, evaluate, spec, prior=None):
    name, branch, ring, parent_ids, radius, begin, end = spec
    seat, wood = g.resolve_study(scene,branch,parent_ids)
    body = [o for o in seat.children if o.type=="EMPTY"]
    check(len(body)==1,(name,"body structure"))
    sub = sorted([o for o in body[0].children if o.type=="EMPTY"],key=lambda o:o.name)
    check(len(sub)==2,(name,"head/tail structure"))
    actors = [wood,seat,*body,*sub]
    if not prior:
        toes = []
        for obj, (sign,digit,claw,_) in sorted(g.resolve_digits(seat,radius).items(),key=lambda p:p[0].name):
            toes.append(dict(name=obj.name,sign=sign,digit=digit,claw=claw,
                             archived_mesh=obj.data.name,source_mesh_sha256=mesh_digest(obj.data),
                             original_track=stable_hash(object_track(obj))))
    else:
        toes = prior["toes"]
        for q in toes:
            obj = scene.objects[q["name"]]
            old_mesh = bpy.data.meshes[q["archived_mesh"]]
            check(obj.parent==seat and stable_hash(object_track(obj))==q["original_track"],
                  (name,obj.name,"toe parent, transform, original action, collection or material changed"))
            check(mesh_digest(old_mesh)==q["source_mesh_sha256"] and old_mesh.use_fake_user,
                  (name,obj.name,"original mesh is not retained byte-equivalent and editable"))
            check(obj.data != old_mesh and obj.data.shape_keys is not None,(obj.name,"missing modified native data"))
            keys = obj.data.shape_keys.key_blocks
            check(len(keys)==end-begin+1 and keys[0].name=="Basis",
                  (obj.name,"missing native integer keys",len(keys)))
            check([k.name for k in keys][1:]==[f"Native bark f{t}" for t in range(begin+1,end+1)],
                  (obj.name,"native key manifest does not span visible interval"))
            channels=obj.data.shape_keys.animation_data.action.fcurves
            check(len(channels)==end-begin,(obj.name,"missing or extra grip F-curves"))
            # Verify every interpolation channel's exact finite support, not just the rendered witnesses.
            curves = {c.data_path:c for c in channels}
            for f in range(begin+1,end+1):
                k=keys[f-begin]
                c=curves[k.path_from_id("value")]
                check([tuple(p.co) for p in c.keyframe_points]==[(f-1,0.),(f,1.),(f+1,0.)]
                      and all(p.interpolation=="LINEAR" for p in c.keyframe_points),
                      (obj.name,f,"grip half-frame interpolation changed"))
    check(len(toes)==TOE_COUNT,(name,"toe donor count"))
    reference = 2897 if begin==2874 else 2972
    frames=(begin-1,begin,begin+.5,reference,reference+.5,reference+1,end-.5,end,end+1)
    historical_clearances=[]
    snapshots=[]
    clearances=[]
    deepest=0.
    for i,t in enumerate(frames):
        dg, pose = scene_pose(evaluate,actors,t)
        snaps=[bool(getattr(scene.objects[q["name"]],flag))
               for q in toes for flag in ("hide_render","hide_viewport")]
        if not prior:
            snapshots.append(dict(frame=t,pose=pose,hidden=snaps))
            continue
        p=prior["snapshots"][i]
        matrix_drift=max(abs(x-y) for A,B in zip(p["pose"],pose) for a,b in zip(A,B) for x,y in zip(a,b))
        check(p["frame"]==t and matrix_drift<1e-7 and snaps==p["hidden"],(name,t,"pose or visibility drift",matrix_drift))
        if t<begin or t>end:
            check(all(snaps),(name,t,"off-season visibility leak"))
            continue
        check(not any(snaps),(name,t,"native bird unexpectedly hidden"))
        bark=g.Bark.live(seat,wood,ring,dg)
        # Independent nearest-triangle query on the saved native branch.
        ew=wood.evaluated_get(dg); temp=ew.to_mesh()
        try:
            tx=seat.evaluated_get(dg).matrix_world.inverted()@ew.matrix_world
            temp.calc_loop_triangles()
            tri=BVHTree.FromPolygons([tx@v.co for v in temp.vertices],
                                     [tuple(p.vertices) for p in temp.loop_triangles],all_triangles=True)
        finally:
            ew.to_mesh_clear()
        for q in toes:
            obj=scene.objects[q["name"]]
            expected,witness=g.fit(bark,q["sign"],q["digit"],q["claw"])
            ev=obj.evaluated_get(dg); mesh=ev.to_mesh()
            try:
                check(len(mesh.vertices)==len(expected),(name,t,obj.name,"saved sweep topology"))
                for idx,lo,hi in witness:
                    point=mesh.vertices[idx].co
                    nearest,normal,_,dist=tri.find_nearest(point,.005)
                    check(nearest is not None,(name,t,obj.name,"saved sole missed native bark"))
                    gap=dist if (point-nearest).dot(normal)>=0 else -dist
                    check(lo<=gap<=hi,(name,t,obj.name,"saved contact out of range",gap))
                    clearances.append(gap)
                    if t in (reference,reference+.5,reference+1):
                        historical_clearances.append(gap)
                    a=idx-g.RADIAL//2
                    compression=min(g.signed_gap(bark,mesh.vertices[j].co) for j in range(a,a+g.RADIAL))
                    check(compression>=lo,(name,t,obj.name,"saved sweep pierces native bark",compression))
                    deepest=min(deepest,compression)
            finally:
                ev.to_mesh_clear()
        print("NATIVE_REOPEN_WITNESS",name,t,len(clearances),flush=True)
    if prior:
        check(len(clearances)==560 and len(historical_clearances)==240,
              (name,"missing reloaded witnesses",len(clearances)))
        if begin==2950:
            original=(-0.05697592860087752,0.09492598474025726)
            attained=(min(historical_clearances)*1e3,max(historical_clearances)*1e3)
            check(max(abs(a-b) for a,b in zip(original,attained))<.002,
                  ("historical full-scene Autumn native witness diverged",original,attained))
        return dict(name=name, frames=list(frames), contacts=len(clearances),
                    clearance_mm=[min(clearances)*1e3,max(clearances)*1e3],compression_mm=-deepest*1e3,
                    previous_r9_full_scene_sample_frames=[reference,reference+.5,reference+1],
                    matching_historical_autumn_extrema_within_2_micrometres=begin==2950)
    return dict(name=name,toes=toes,snapshots=snapshots)


def protected_inventory(scene, all_toe_names):
    # Ignore only the 32 opt-in replacement datablocks. Other mesh geometry,
    # source shape-key coordinates, material membership, tracks and scene camera are compared.
    meshes={}
    objects=[]
    for o in sorted(scene.objects,key=lambda x:x.name):
        if o.name in all_toe_names:
            continue
        name=o.data.name if o.data else None
        if o.type=="MESH" and name not in meshes:
            meshes[name]=mesh_digest(o.data)
        objects.append([o.name,name,object_track(o)])
    scene_cameras={s.name:s.camera.name if s.camera else None for s in bpy.data.scenes if not s.name.startswith("TEMP Maple R10")}
    return dict(objects=len(objects),meshes=len(meshes),sha256=stable_hash([objects,meshes,scene_cameras]))


def main():
    check(bpy.app.version == (4,3,2),("unexpected Blender version",bpy.app.version_string))
    args=sys.argv[sys.argv.index("--")+1:]
    mode, script_path, cache = args[:3]
    source=Path(script_path)
    check(git_blob(source.read_bytes())==BASE_BLOB,"exact original named grip source not supplied")
    mod=importlib.util.spec_from_file_location("exact_grip_r9",source)
    g=importlib.util.module_from_spec(mod);mod.loader.exec_module(g)
    scene=bpy.data.scenes[g.SCENE];bpy.context.window.scene=scene
    archive=digest_file(bpy.data.filepath)
    author_script=Path(__file__).with_name("author_grip_r10.py")
    spec=importlib.util.spec_from_file_location("author_grip_r10_deps",author_script)
    creator=importlib.util.module_from_spec(spec);spec.loader.exec_module(creator)
    all_actors=set()
    pre=json.loads(Path(cache).read_text()) if mode=="candidate" else None
    for i,(_,branch,_,vertex_ids,radius,_,_) in enumerate(g.SITES):
        seat,wood=g.resolve_study(scene,branch,vertex_ids)
        all_actors.update((seat,wood))
        bodies=[o for o in seat.children if o.type=="EMPTY"]
        all_actors.update(bodies)
        for b in bodies:
            all_actors.update(o for o in b.children if o.type=="EMPTY")
        toes=[scene.objects[q["name"]] for q in pre["sites"][i]["toes"]] if pre else g.resolve_digits(seat,radius)
        all_actors.update(toes)
    # Compute baseline protected inventory outside temporary collection membership.
    ev=creator.temporary_scene(scene,all_actors)
    print("MAPLE_R10_AUDIT_SCOPE",len(ev.objects),flush=True)
    if mode=="baseline":
        check(len(args)==3 and archive==g.BASE,"unexpected R9 baseline")
        sites=[take_site(g,scene,ev,spec) for spec in g.SITES]
        toes={q["name"] for s in sites for q in s["toes"]}
        print("MAPLE_R10_BASELINE_WITNESSES",len(toes),flush=True)
        check(len(toes)==32,"missing original digits and claws")
        result=dict(schema="maple-r10-native-baseline-v1",input_sha256=archive,sites=sites,
                    original_native_inventory=protected_inventory(scene,toes))
    elif mode=="candidate":
        check(len(args)==4 and archive!=g.BASE,"candidate must be distinct from baseline and have author receipt")
        prior=json.loads(Path(cache).read_text())
        author=json.loads(Path(args[3]).read_text())
        check(prior["input_sha256"]==g.BASE and author["baseline_sha256"]==g.BASE and
              [author["results"][0]["contact_points"],author["results"][1]["contact_points"]]==[7760,7600],
              "full-span exact author proof missing")
        check(bpy.data.texts.get("Maple R10 | Native White-eye Grip Proof") is not None,
              "embedded author proof lost in save")
        check(len(prior["sites"])==2,"baseline scope missing")
        sites=[take_site(g,scene,ev,spec,b) for spec,b in zip(g.SITES,prior["sites"],strict=True)]
        toes={q["name"] for s in prior["sites"] for q in s["toes"]}
        protected=protected_inventory(scene,toes)
        check(protected==prior["original_native_inventory"],"non-toe native object inventory changed")
        result=dict(schema="maple-r10-grip-native-reopen-v1",original_r9_sha256=g.BASE,
                    candidate_sha256=archive,candidate_bytes=Path(bpy.data.filepath).stat().st_size,
                    authored_native_contact_count=15360,reopened_contacts=sum(s["contacts"] for s in sites),
                    reopened_sites=sites,protected_source=protected,
                    exact_original_toe_meshes_and_hide_actions_retained=32,
                    isolated_native_dependency_evaluation=True,full_scene_runtime_not_replayed=True,
                    visual_acceptance=False)
    else:
        raise RuntimeError("expected baseline or candidate mode")
    print(LABEL+json.dumps(result,sort_keys=True),flush=True)


if __name__=="__main__":
    main()
