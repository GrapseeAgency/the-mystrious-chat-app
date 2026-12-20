"""Wisteria living-bark bounded native functional witness, no save.

The tested author is pinned R9's author-living-seats.py. Visible original
geometry must be genuinely in the depsgraph; hidden cache matrices are never
reported as parity. Phone/app, all dates and physical material not tested.
"""
from array import array
from collections import defaultdict
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import traceback

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
OUT=Path(sys.argv[sys.argv.index("--")+1]).resolve(strict=True)
BASE="b46a87e60edb7032f768e84161f7a4c26959bd7b4a16fbe096b873d0ff2401e7"
AUTHOR_BLOB="db4818a43fccf2a18f162a2a3497554577e13e62"
DOMAINS=(94,320,420,527,622,726,810,978,1016,1084)
CENTER_LIMIT=.0115
CENTER_RECONCILE=.00020
FROZEN_CAP_LIMIT=.0002
RAIL_LIMIT=.00005
PROTECT=("A · stem","A · root0","A · root1","A · root2","A · arm0","A · arm3","A · arm4",
         "A · arm2.side0","Hooked apex • 00","Hooked apex • 01","Hooked apex • 02",
         "Hooked apex • 03","Bronze primordium • 00","Bronze primordium • 02",
         "Twining stem · 00","Mature twin · 0","Mature twin · 1",
         "Fujidana · Mejiro · native perch frame","Fujidana · cedar upright 1.1",
         "Fujidana · shallow fieldstone 1.1","Fujidana · first split stake")


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def object_sha(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode()+raw,usedforsecurity=False).hexdigest()


def json_digest(val):
    return hashlib.sha256(json.dumps(val,sort_keys=True,ensure_ascii=False,allow_nan=False,
                                     separators=(",",":")).encode()).hexdigest()


def raw_read(coll,attr,dtype,width):
    data=array(dtype,[0])*len(coll)*width
    coll.foreach_get(attr,data)
    return len(coll),hashlib.sha256(data.tobytes()).hexdigest()


def geom(ob):
    d=ob.data
    if ob.type=="MESH":
        return (raw_read(d.vertices,"co","f",3),raw_read(d.edges,"vertices","i",2),
                raw_read(d.loops,"vertex_index","i",1),raw_read(d.polygons,"loop_start","i",1),
                raw_read(d.polygons,"loop_total","i",1),raw_read(d.polygons,"material_index","i",1))
    if ob.type=="CURVE":
        return [(s.type,s.use_cyclic_u,
                 [(tuple(p.co),tuple(p.handle_left),tuple(p.handle_right),p.radius,p.tilt) for p in s.bezier_points],
                 [(tuple(p.co),p.radius,p.tilt) for p in s.points]) for s in d.splines]
    return None


def shape_state(ob):
    key=getattr(ob.data,"shape_keys",None)
    return [(k.name,k.value,k.mute) for k in key.key_blocks] if key else []


def serial(v):
    if isinstance(v,(str,int,float,bool,type(None))):
        return v
    if isinstance(v,bpy.types.ID):
        return (v.bl_rna.identifier,v.name)
    try:
        return [serial(x) for x in v]
    except TypeError:
        return str(v)


def material_sig(m):
    if m is None:
        return None
    t=m.node_tree
    ns=[]
    if t:
        for n in sorted(t.nodes,key=lambda a:a.name):
            im=getattr(n,"image",None)
            ns.append((n.name,n.bl_idname,n.mute,
                       [(s.identifier,serial(s.default_value)) for s in n.inputs if hasattr(s,"default_value")],
                       (im.name,im.source,im.filepath,tuple(im.size),im.colorspace_settings.name) if im else None))
    return json_digest((m.name,m.use_nodes,tuple(m.diffuse_color),m.roughness,m.metallic,ns,
           sorted((x.from_node.name,x.from_socket.identifier,x.to_node.name,x.to_socket.identifier)
                  for x in t.links) if t else []))


def slots(o):
    return tuple(s.material.name if s.material else None for s in o.material_slots)


def flags(o):
    return (bool(o.hide_viewport),bool(o.hide_render))


def is_hidden(fs):
    assert fs[0]==fs[1],("split viewport/render visibility",fs)
    return fs[0]


def require_evaluated(o,dg,index):
    e=o.evaluated_get(dg)
    assert e.is_evaluated and e.original==o and index.get(o.name)==e,(o.name,"no genuine evaluated ID")
    return e


def native_protected(probes,author,dg,index):
    output={}
    for o in probes:
        e=o.evaluated_get(dg)
        fs=flags(o)
        assert flags(e)==fs, (o.name,"original/evaluated visibility differs")
        hidden=is_hidden(fs)
        raw={"flags":fs,"original_structure_action":author.original_fingerprint(o),
             "raw_geom":geom(o),"raw_shape_inputs":shape_state(o),"raw_material_slots":slots(o)}
        if hidden:
            # Intentionally exclude hidden graph-less transform and geometry.
            # Raw source and both hide flags are still strict invariants.
            output[o.name]=(json_digest(raw),None)
            continue
        e=require_evaluated(o,dg,index)
        native=(tuple(tuple(r) for r in e.matrix_world),geom(e),shape_state(e),slots(e))
        output[o.name]=(json_digest(raw),json_digest(native))
    return output


def native_curve_points(o,dg,e):
    c=o.to_curve(dg,apply_modifiers=True)
    assert c and len(c.splines)==1 and c.splines[0].type=="POLY",o.name
    try:
        return [e.matrix_world@p.co.xyz for p in c.splines[0].points],float(c.bevel_depth)
    finally:
        o.to_curve_clear()


def world_branch_bvh(e):
    m=e.data
    verts=[e.matrix_world@v.co for v in m.vertices]
    faces=[tuple(p.vertices) for p in m.polygons]
    assert len(verts)>20 and faces,e.name
    return BVHTree.FromPolygons(verts,faces,all_triangles=False)


def rendered_cap(o,e,center,axis,bevel):
    mesh=e.to_mesh()
    assert mesh and len(mesh.vertices)>15,o.name
    try:
        vertices=[e.matrix_world@v.co for v in mesh.vertices]
        hits=[p for p in vertices if abs((p-center).dot(axis))<=.00038 and (p-center).length<=bevel*1.15]
        rim=[p for p in hits if (p-center).length>=bevel*.70]
        assert len(rim)>=6,(o.name,"deformed mesh has no corroborating tube rim",len(rim),bevel)
        centroid=sum(rim,Vector((0,0,0)))/len(rim)
        assert (centroid-center).length<.0007,(o.name,"unbalanced rendered cap")
        return rim,(centroid-center).length
    finally:
        e.to_mesh_clear()


def nearest(tree,p):
    hit,n,poly,r=tree.find_nearest(p)
    assert hit is not None and n is not None and math.isfinite(r)
    return r,(p-hit).dot(n)


def tie_measure(tie,mod,points,arm,saddle,dg,index,anchor=None):
    output={"tie_flags":flags(tie),"saddle_flags":flags(saddle),"arm_flags":flags(arm)}
    for item in (tie,saddle,arm):
        assert flags(item)==flags(item.evaluated_get(dg)),item.name
    h,sh,ah=(is_hidden(output[n]) for n in ("tie_flags","saddle_flags","arm_flags"))
    if anchor is not None:
        # Driver should never hide geometry otherwise in reach and eligible.
        if not ah and bpy.context.scene.frame_current>=420:
            eval_anchor=require_evaluated(anchor,dg,index)
            arm_eval=require_evaluated(arm,dg,index)
            rail=tie.matrix_world@points[0]
            reach=(rail-eval_anchor.matrix_world.translation).length
            limit=float(tie.animation_data.drivers[0].driver.expression.rsplit(" ",1)[1])
            assert h==sh==(reach>limit),(tie.name,"visibility not explained by evaluated reach",reach,limit,h,sh)
            output.update(reach_m=reach,allowed_reach_m=limit)
        else:
            assert h and sh,(tie.name,"shown before safe seasonal stage or without bark")
    if h:
        return output|{"center":None}
    assert not (ah or sh),(tie.name,"shown tie without both bark and saddle")
    e=require_evaluated(tie,dg,index)
    se=require_evaluated(saddle,dg,index)
    wood=require_evaluated(arm,dg,index)
    track,bevel=native_curve_points(tie,dg,e)
    saddle_track,saddle_bevel=native_curve_points(saddle,dg,se)
    assert len(track)==3 and len(saddle_track)==5
    rail,middle,center=track
    hook_target=require_evaluated(mod.object,dg,index)
    predicted=hook_target.matrix_world@mod.matrix_inverse@points[-1]
    assert (predicted-center).length<CENTER_RECONCILE,(tie.name,"deformed native curve does not agree with active hook")
    assert (e.matrix_world@points[0]-rail).length<RAIL_LIMIT
    assert (e.matrix_world@points[1]-middle).length<RAIL_LIMIT
    bark=world_branch_bvh(wood)
    rim,render_error=rendered_cap(tie,e,center,(center-middle).normalized(),bevel)
    distance,signed=nearest(bark,center)
    rim_samples=[nearest(bark,p) for p in rim]
    saddle_samples=[nearest(bark,p) for p in saddle_track]
    return output | {"rail":list(rail),"middle":list(middle),"center":list(center),
         "native_bevel_m":bevel,"rim_vertex_count":len(rim),"curve_vs_hook_center_m":(predicted-center).length,
         "rendered_rim_center_residual_m":render_error,"center_distance_m":distance,"signed_center_normal_m":signed,
         "rim_minimum_surface_gap_m":min(row[0] for row in rim_samples),
         "rim_minimum_signed_normal_m":min(row[1] for row in rim_samples),
         "saddle_nearest_control_gap_m":min(row[0] for row in saddle_samples),
         "saddle_bevel_m":saddle_bevel}


def sample(scene,probes,jobs,author):
    records={}
    wanted={o.name for o in probes}
    for item in jobs:
        tie,mod,points,arm,saddle,anchor=item
        wanted.update(o.name for o in (tie,mod.object,arm,saddle,anchor) if o is not None)
    for frame in DOMAINS:
        scene.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        idx={o.name:o for o in dg.objects if o.name in wanted}
        output={"protected":native_protected(probes,author,dg,idx),"contacts":{}}
        for tie,mod,points,arm,saddle,anchor in jobs:
            output["contacts"][tie.name]=tie_measure(tie,mod,points,arm,saddle,dg,idx,anchor)
        records[frame]=output
        print("LIVING BARK f",frame,"native objects",sum(row[1] is not None for row in output["protected"].values()),
              "active ties",sum(v["center"] is not None for v in output["contacts"].values()),flush=True)
    return records


def build_jobs(c,scene,author):
    scene.frame_set(author.BIND)
    trace=json.loads(c["Fujidana measured native support receipt"])
    ties=sorted((o for o in c.objects if o.name.startswith(author.PREFIX+"batten tether ")),key=lambda o:o.name)
    assert len(ties)==len(trace["mature_support_seats"])==4
    jobs=[]
    for tie in ties:
        h,points,row=author.original_site(tie,trace)
        arm=scene.objects[row["arm"]]
        name=tie.name.split()[-1]
        saddle=scene.objects[author.PREFIX+"measured fibre seat "+name]
        jobs.append((tie,h,points,arm,saddle,None))
    return jobs


def edit(c,scene,jobs,author,report):
    scene.frame_set(author.BIND)
    after=[]
    for tie,h,points,arm,saddle,_ in jobs:
        label=tie.name.split()[-1]
        target=author.endpoint(h,points[-1])
        saddle_matrix=saddle.matrix_world.copy()
        anchor,tri=author.bind_triangle(c,arm,target,label,bpy.context.evaluated_depsgraph_get())
        h.object=anchor
        h.matrix_inverse=anchor.matrix_world.inverted()@tie.matrix_world
        saddle.parent=anchor
        saddle.matrix_parent_inverse=anchor.matrix_world.inverted()
        saddle.matrix_basis=saddle_matrix
        bpy.context.view_layer.update()
        assert (author.endpoint(h,points[-1])-target).length<FROZEN_CAP_LIMIT, label
        reach=author.route_visibility(c,tie,saddle,arm,anchor,points,label)
        report[tie.name]={"native_host":arm.name,"triangle":list(tri),"reach_m":reach}
        after.append((tie,h,points,arm,saddle,anchor))
    return after


def mat_fingerprint(owners):
    materials={s.material.name:s.material for o in owners for s in o.material_slots if s.material}
    return {n:material_sig(m) for n,m in sorted(materials.items())}


def scene_clock(s):
    return (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base,
            tuple((m.name,m.frame,m.camera.name if m.camera else None) for m in s.timeline_markers))


def assess(before,after,result,bind):
    for f in DOMAINS:
        assert before[f]["protected"]==after[f]["protected"],(f,"protected visible native geometry, action, material, or visibility mismatch",
            [k for k in before[f]["protected"] if before[f]["protected"][k]!=after[f]["protected"][k]])
    same=defaultdict(list)
    withheld=[]
    for f in DOMAINS:
        for name,b in before[f]["contacts"].items():
            a=after[f]["contacts"][name]
            if a["center"] is None:
                if b["center"] is not None:
                    withheld.append({"frame":f,"tie":name,"reach_m":a.get("reach_m"),"limit_m":a.get("allowed_reach_m")})
                continue
            assert b["center"] is not None,(f,name,"new visible tie had no comparison")
            assert math.dist(a["rail"],b["rail"])<RAIL_LIMIT and math.dist(a["middle"],b["middle"])<RAIL_LIMIT,(f,name,"fixed rail/card moved")
            assert a["center_distance_m"]<CENTER_LIMIT,(f,name,"active cord center is not close enough to actual bark",a["center_distance_m"])
            assert a["signed_center_normal_m"]>-(a["native_bevel_m"]+.001),(f,name,"center embedded materially past bark",a["signed_center_normal_m"])
            if f==bind:
                assert math.dist(a["center"],b["center"])<FROZEN_CAP_LIMIT,(f,name,"frozen bind endpoint moved")
            same[name].append([f,b["center_distance_m"],a["center_distance_m"]])
    result["withheld_baseline_visible_poses"]=withheld
    result["common_pairs"]={k:v for k,v in same.items()}
    assert len(same)==4 and all(len(v)>=3 and any(row[0]==bind for row in v) for v in same.values()),("insufficient representative matched contact samples",same)
    for name,rows in same.items():
        assert max(row[2] for row in rows)<=max(row[1] for row in rows)+.00020,(name,"per-tie clearance regressed")
    old=max(row[1] for rows in same.values() for row in rows)
    new=max(row[2] for rows in same.values() for row in rows)
    result["worst_common_pair_m"]={"before":old,"after":new}
    assert new+.0001<old,("no defensible active worst-case contact improvement",old,new)


def write(result,source):
    result["masters_unchanged"]=sha(source)==BASE
    assert result["masters_unchanged"]
    p=OUT/"Wisteria-R10-Living-Bark-Functional.scratch.json"
    with p.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2,ensure_ascii=False,allow_nan=False)
        f.write("\n")
    print("WISTERIA_FUNCTIONAL_BARK",result["status"],p.stat().st_size,flush=True)


def main():
    path=OUT/"author-living-seats.pinned.py"
    assert object_sha(path.read_bytes())==AUTHOR_BLOB
    spec=importlib.util.spec_from_file_location("pinned_wisteria_author",path)
    author=importlib.util.module_from_spec(spec);spec.loader.exec_module(author)
    source=Path(bpy.data.filepath).resolve(strict=True)
    assert bpy.app.version==(4,3,2) and sha(source)==BASE and source.stat().st_size==104721496
    scene=bpy.data.scenes["Ochiba • Japanese wisteria"]
    bpy.context.window.scene=scene
    c=bpy.data.collections[author.PREFIX+"editable support"]
    probes=tuple(scene.objects[n] for n in PROTECT)
    result={"source_sha256":BASE,"source_bytes":source.stat().st_size,"pinned_author_blob":AUTHOR_BLOB,
            "blender":bpy.app.version_string,"sample_frames":DOMAINS,"protected_object_names":PROTECT,
            "center_bark_gap_limit_m":CENTER_LIMIT,"rail_displacement_limit_m":RAIL_LIMIT,
            "frozen_bind_displacement_limit_m":FROZEN_CAP_LIMIT,"scope":"Scratch native evidence only; no binary save or evergreen/full app proof."}
    try:
        result["stage"]="baseline"
        jobs=build_jobs(c,scene,author)
        support_owners=tuple(o for job in jobs for o in (job[0],job[4]))
        clock0=scene_clock(scene)
        m0=mat_fingerprint(probes+support_owners)
        result["baseline"]=sample(scene,probes,jobs,author)
        result["stage"]="additive_author"
        result["seat_targets"]={}
        updated=edit(c,scene,jobs,author,result["seat_targets"])
        result["stage"]="post_author"
        result["after"]=sample(scene,probes,updated,author)
        result["stage"]="paired_acceptance"
        scene.frame_set(author.BIND)  # Compare animated material inputs at the exact same frame.
        assert clock0==scene_clock(scene),"authored calendar or cameras changed"
        assert mat_fingerprint(probes+support_owners)==m0,"authored material descriptions/slots changed"
        result["protected_material_digests"]=m0
        assess(result["baseline"],result["after"],result,author.BIND)
        result["status"]="bounded_native_functional_improvement_no_save"
    except Exception as e:
        result["status"]="rejected_functional_evidence"
        result["error"]=str(e)
        result["trace"]=traceback.format_exc()
        write(result,source)
        raise
    write(result,source)


if __name__=="__main__":
    main()
