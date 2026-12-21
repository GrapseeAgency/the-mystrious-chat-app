"""Opt-in hosted watcher payload. Do not launch before the parent reviews the scope.
Uses one exact full-local original scene, one requested frame, no save/write/render."""
from array import array
from hashlib import file_digest, sha256
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from maple_f_witness import (CHECKS, F, PARENT, STATIONS, WOOD, capture_current_wood_and_camera,
                             projection, proper_hits, ring_centres)

SOURCE = "9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
COMMIT = "5593abf167cb595431aa0c5a9ca3071004fd7b8c"
BLOB = "dfd0836dffa50cb7ebb8ff1be839072fd83966c5"
LEDGER = "Maple | Finding the Crown · Native growth ledger"
PAIR = "First forks · stem and leaf correspondence.json"
CARRIER = "Acer | young leaf pairs · original node stations"
TEXTS = {LEDGER: "50cc1b0cf63c4403adc0fb43ad371d6fc41c01c18c23b742608fcfb66a995794",
         PAIR: "6180f1ae2b0c1b68eef0d25f9e18013078e869483fbafb56609f067332d01d84"}

def need(ok, reason):
    if not ok:
        raise RuntimeError(reason)

def source_bindings(s, l):
    d = bpy.data
    for name, want in TEXTS.items():
        need(name in d.texts and sha256(d.texts[name].as_string().encode()).hexdigest() == want,
             "embedded source text did not match original bytes")
    g, h = (json.loads(d.texts[p].as_string()) for p in (LEDGER, PAIR))
    need(len(h["pairs"]) == 5508, "wrong station graph")
    row, = (r for r in g["branch_rows"] if r["id"] == WOOD)
    need((row["source_parent"],row["birth"],row["finish"], row["cohort"]) == (PARENT,6,18,1)
         and row["original_probe"]["leaf_ids"] == [12,13], "wrong native calendar or shoot")
    for j, side in ((12,-1),(13,1)):
        need(h["pairs"][j][:5] == [j,WOOD,"3024ffaa49733acc69c14392",side,.735],
             "unexpected original slot/side")
    need(CARRIER in l.objects and g["seats"]["object"] == CARRIER
         and len(s.objects)==20919, "whole authored main layer not present")
    o = l.objects[CARRIER]
    need(len(o.data.vertices)==5508, "original owner station count changed")
    result={}
    for n, digest, expect in [
      ("shoot_id","c754bf94a61696943fb6e6b530a05616e053be0689bcdebe053eb735d7e64c8e",STATIONS),
      ("finding_crown_owner_slot","5346299b3121aeb44e69afcf91981f2443a3d8d0da91ad082781d068701d2ad2",{12:9,13:9}),
      ("variant","a0e795c22e4c5f6c1dec3811e149aed6a1409637c7ee26e439f9ce8fa9541b79",{12:10,13:1})]:
        a=o.data.attributes[n]
        need(a.domain=="POINT" and a.data_type=="INT" and len(a.data)==5508, "wrong owner field domain")
        values=array("i",[0])*5508
        a.data.foreach_get("value",values)
        need(sha256(np.asarray(values,dtype="<i4").tobytes()).hexdigest()==digest, "owner field bytes mismatch")
        need({j:values[j] for j in (12,13)}==expect,"wrong owner rows")
        if n=="shoot_id":
            need(all(values.count(x)==1 for x in STATIONS.values()), "non-unique original ID")
        result[n] = expect
    return result

def genuine_cut_camera():
    # This checks only the exact shot identity and frame offset, not visual cut equivalence.
    life=bpy.data.scenes["Maple | One continuous life"]
    q, = (x for x in life.sequence_editor.sequences if x.name == "SQ02 · Same seedling across the years")
    need(q.type=="SCENE" and q.scene.name=="Maple | Between the Lobes" and q.scene_camera.name==F
         and q.frame_start==168 and q.frame_final_start==168 and q.frame_final_end==3288,
         "unexpected composite source pointer or frame offset")
    need((life.render.resolution_x,life.render.resolution_y,life.render.resolution_percentage,
          life.render.pixel_aspect_x,life.render.pixel_aspect_y)==(960,720,100,1.,1.), "wrong original F viewport")

def wood_contact(child,parent):
    c,p = child["world_m"],parent["world_m"]
    # Require strict proper intersections within the authored first two child rings.
    # Reciprocal target hits must also be child-root faces. Crossings elsewhere are recorded, not accepted.
    ce,pe = child["mesh_edges"],parent["mesh_edges"]
    ct,pt = child["triangles"],parent["triangles"]
    f=list(proper_hits(c,ce,p,pt))
    r=list(proper_hits(p,pe,c,ct))
    fs={i for i,j in f if max(ce[i])<32}
    rs={i for i,j in r if max(ct[j])<32}
    return {"original_child_edges_through_parent_at_root":len(fs),
            "original_parent_edges_through_child_root":len(rs),
            "all_original_child_edges_through_parent":len({i for i,j in f}),
            "all_original_parent_edges_through_child":len({i for i,j in r}),
            "strict_reciprocal_root_contact":bool(fs and rs)}

def xy(p, m):
    h=m @ np.r_[p,1.]
    return (h[:2]/h[3]*.5+.5)*[960,720]

def visible_wood(s,dg, A, child):
    # True original F native viewport snapping rays. No render/pixels/material alpha.
    # Blender 4.3.2 Scene.ray_cast's object iteration includes GeometrySet instances.
    cv=A["camera_world_to_clip"]; origin=A["camera_world"][:3,3]
    cw=child["world_m"]; tr=child["triangles"]
    b=projection(cw,cv)
    need(b["inside_view"],"child not fully in original F frustum")
    c=cw[tr].mean(axis=1)
    v=np.cross(cw[tr[:,1]]-cw[tr[:,0]],cw[tr[:,2]]-cw[tr[:,0]])
    rn=max(np.linalg.norm(v,axis=1).max(),1e-30)
    front=np.einsum("ij,ij->i",origin-c,v)>rn*1e-7
    selectors=np.maximum.reduce(tr,axis=1)//16
    witness=[]
    for ring in (2,5,8,11):
        eligible=np.flatnonzero(front&(selectors==ring))
        if len(eligible)==0: continue
        j=eligible[np.argmin(np.linalg.norm(origin-c[eligible],axis=1))]
        p=c[j]; u=p-origin
        dist=np.linalg.norm(u)
        yes, loc, _normal, index, obj, mat=s.ray_cast(dg,Vector(origin),Vector(u/dist),distance=float(dist+.005))
        point_l2=float(np.linalg.norm(np.asarray(loc)-p)) if yes else None
        direct_same_actor=bool(yes and obj and obj.get("source_organ_id")==WOOD
                               and np.max(np.abs(np.asarray(mat)-A["child_world_matrix"]))<2e-6)
        accepted=bool(direct_same_actor and point_l2 is not None and point_l2<=0.002)
        witness.append({"ring":ring,"direct_same_original_first_hit":direct_same_actor,
            "face_index":int(index),"distance_from_expected_m":point_l2,
            "viewport_xy_px_bottom_left":xy(p,cv).tolist(),"accepted":accepted})
    z=np.asarray([r["viewport_xy_px_bottom_left"] for r in witness if r["accepted"]])
    span=float(np.linalg.norm(z[:,None]-z[None,:],axis=-1).max()) if len(z)>=2 else 0.
    return {"projection":b,"viewport_first_hits":witness,"sampled_first_hit_span_px":span,
            "any_first_hit":bool(len(z)),"mode":dg.mode,
            "scope":"viewport geometric first hits only; not render visibility, photometric legibility, or continuity"}

def main():
    need(len(sys.argv[sys.argv.index("--")+1:])==1,"one exact frame is required")
    t=int(sys.argv[-1]); need(t in CHECKS,"wrong sample")
    master=Path(bpy.data.filepath)
    need(master.is_file() and master.stat().st_size==104056687,"main input size")
    with master.open("rb") as inp: need(file_digest(inp,"sha256").hexdigest()==SOURCE,"main input digest")
    need(tuple(bpy.app.version)==(4,3,2),"pinned Blender runtime only")
    need(not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False),
         "external dependencies are not admitted")
    s=bpy.data.scenes["Maple | Between the Lobes"]; l=s.view_layers["ViewLayer"]
    genuine_cut_camera()
    raw=source_bindings(s,l)
    w=bpy.context.window
    need(w is not None,"native render layer cannot be specified without actual scene context")
    w.scene=s; w.view_layer=l
    print("F_NATIVE_SOURCE_BOUND",t,flush=True)
    s.frame_set(t)
    dg=bpy.context.evaluated_depsgraph_get()
    A=capture_current_wood_and_camera(s,l,dg,t)
    A["child_world_matrix"]=np.asarray(l.objects["Wood "+WOOD].evaluated_get(dg).matrix_world)
    c=A[WOOD]; p=A[PARENT]
    ring=ring_centres(c["world_m"],np.arange(192).reshape(12,16))
    length=float(np.linalg.norm(np.diff(ring,axis=0),axis=1).sum()*1000)
    need(length>0,"not positive wood")
    print("F_NATIVE_WOOD_READ",t,flush=True)
    seat=wood_contact(c,p)
    framing=visible_wood(s,dg,A,c)
    accepted=seat["strict_reciprocal_root_contact"] and framing["any_first_hit"]
    if t==18: accepted=accepted and framing["sampled_first_hit_span_px"]>2.
    doc={"scope":"original authored F wood only; no render or continuity",
          "source_sha256":SOURCE,"source_commit":COMMIT,"source_git_blob":BLOB,"main_frame":t,"display_frame":t+167,
          "authored_layer":l.name,"original_camera":F,"camera_world_matrix":A["camera_world"].tolist(),
          "camera_optics":A["optics"],"native_perspective_world_to_clip":A["camera_world_to_clip"].tolist(),
          "original_wood_id":WOOD,"original_wood_parent_id":PARENT,"wood_length_mm":length,
          "wood_ring_topology_sha256":c["source_topology_sha256"],"base_xyz_m":ring[0].tolist(),"tip_xyz_m":ring[-1].tolist(),
          "wood_contact":seat,"viewport_F":framing,"raw_leaf_source_identities":raw,
          "leaf_gate":"HOLD: original slot to final live palmate occurrence unproven on stock 4.3.2; no petiole result"}
    if accepted:
        print("F_NATIVE_PASS_CANDIDATE "+json.dumps(doc,sort_keys=True,allow_nan=False),flush=True)
    else:
        # Failing geometry is documented as a hold marker only, never exported as a per-date success receipt.
        print("F_NATIVE_HOLD "+json.dumps({"t":t,"wood_contact":seat,"viewport_F":framing},
                                        sort_keys=True,allow_nan=False),flush=True)
        raise RuntimeError("native wood contact or F viewport gate held")

if __name__=="__main__":
    main()
