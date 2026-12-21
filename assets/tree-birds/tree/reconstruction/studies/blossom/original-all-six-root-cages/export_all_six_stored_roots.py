"""Static source-cage export of the real R11 trunk and six root tongues.
Usage: python export_all_six_stored_roots.py EXACT.blend audit_first_leader.py EMPTY_FOLDER
"""
import contextlib,hashlib,io,json,sys
from pathlib import Path
import numpy as np
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
AUDIT="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
def sha(b):return hashlib.sha256(b).hexdigest()
def f32(v):return np.array(v,dtype="<f4").tobytes()
def j(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,allow_nan=False).encode()
if len(sys.argv)!=4 or sys.flags.optimize:raise SystemExit(__doc__)
q=Path(sys.argv[2]).read_bytes();assert sha(q)==AUDIT
g={}
with contextlib.redirect_stdout(io.StringIO()) as out:
    exec(compile(q,"<pinned original-cage audit>","exec"),g)
baseline=json.loads(out.getvalue());assert baseline["master_sha256"]==MASTER
names=["TRUNK"]+[f"Collar tongue {i:02d}" for i in range(6)]
rs={n:g["object_record"](n) for n in names}
assert [(len(r[2]),len(r[3]),len(r[4])) for r in rs.values()]==[(374,748,376)]+[(64,120,58)]*6
tr=rs["TRUNK"]; root_group="Rootflare | seat the six original shoulders"
trunk_group="Rootflare | true root shoulder profile"
assert all(rs[n][5]==[["Rootflare | lower shoulder",57,7,root_group],["Rounded root grain",1,7,None]] for n in names[1:])
root_pointers={rs[n][6][root_group] for n in names[1:]}
assert len(root_pointers)==1
def ramp(t,ls,clock,map_,target,socket,span):
    n=t[map_]
    assert t[clock]["type"]=="GeometryNodeInputSceneTime" and n["type"]=="ShaderNodeMapRange"
    f=n["defaults"]
    bounds=[f[k] for k in ("From Min","From Max","To Min","To Max")]
    assert bounds==[*span,0.,1.]
    assert {(clock,"Frame",map_,"Value"),(map_,"Result",target,socket)}<=ls
    return {"source_frames":span,"source_response_range":[0,1],"feeds":[target,socket]}
ng0,lk0=g["graph"](tr[6][trunk_group])
ng1,lk1=g["graph"](next(iter(root_pointers)))
r0=ramp(ng0,lk0,"Scene Time","Map Range.001","Vector Math.013","Scale",[204,337])
r1=ramp(ng1,lk1,"Scene Time","Map Range.001","Math","Value_001",[204,337])
r2=ramp(ng1,lk1,"Scene Time.001","Map Range.002","Math.003","Value_001",[127,210])
assert {("Named Attribute","Attribute","Math.004","Value_001"),("Math.004","Value","Vector Math.002","Scale"),
        ("Named Attribute.001","Attribute","Vector Math.003","Vector"),
        ("Math","Value","Vector Math.003","Scale"),
        ("Vector Math.003","Vector","Vector Math.004","Vector"),
        ("Vector Math.002","Vector","Vector Math.004","Vector_001"),
        ("Vector Math.004","Vector","Set Position","Offset")}<=lk1
assert ng1["Named Attribute"]["defaults"]["Name"]=="yd_flare_root_guide"
assert ng1["Named Attribute.001"]["defaults"]["Name"]=="yd_flare_tongue_delta"
assert {("Map Range.001","Result","Math.003","Value_001"),
        ("Math.004","Value","Store Named Attribute","Value")}<=lk0
fieldspec={
    "trunk":[("yd_flare_slot_a",1,"<i4","vdata"),("yd_flare_slot_b",1,"<i4","vdata"),
             ("yd_flare_span",1,"<f4","vdata"),("yd_flare_cuff",1,"<f4","vdata"),
             ("yd_flare_lift",1,"<f4","vdata"),("crease_edge",1,"<f4","edata"),
             ("yd_flare_edge_relax",1,"<f4","edata")],
    "root":[("yd_flare_root_guide",1,"<f4","vdata"),("yd_flare_tongue_delta",3,"<f4","vdata")]}
def fields(rec,kind):
    found={}
    for k,component,dt,dom in fieldspec[kind]:
        n=len(rec[2] if dom=="vdata" else rec[3])
        val,which=g["raw_attribute"](rec[1],k,n*component,dt)
        assert which==dom and np.isfinite(val).all()
        shape=val.reshape(n,component)
        found[k]={"domain":"POINT" if dom=="vdata" else "EDGE","components":component,
                  "count":n,"min":shape.min(0).tolist(),"max":shape.max(0).tolist(),
                  "nonzero_elements":int(np.count_nonzero(val)),"original_array_sha256":sha(val.tobytes())}
    return found
def contact(a,b):
    x=g["alignments"](a[2],a[3],b[2],b[4],0)
    y=g["alignments"](a[2],a[3],b[2],b[4],1)
    pairs=sorted(x.keys()&y.keys())
    return {"edge_face_pairs":len(pairs),"unique_edges":len({i for i,_ in pairs}),"zero_based_pairs":pairs}
contacts={}
for n in names[1:]:
    a=contact(rs[n],tr);b=contact(tr,rs[n])
    contacts[n]={"shoulder_to_trunk":a,"trunk_to_shoulder":b,
                 "status":"stored_transverse_overlap" if a["edge_face_pairs"] or b["edge_face_pairs"] else
                          "contact_unproven_in_stored_cage"}
assert [x["status"] for x in contacts.values()]==["contact_unproven_in_stored_cage"]*5+["stored_transverse_overlap"]
assert [contacts[names[-1]][k]["edge_face_pairs"] for k in ("shoulder_to_trunk","trunk_to_shoulder")]==[2,8]
lines=["# Original Yoshino R11 trunk and six saved root-shoulder cages. Native Blender XYZ, no materials."]
oi=1; expected={}; objects={}
for n,r in rs.items():
    key=n.replace(" ","_")
    pts,faces=r[2],r[4]
    lines.append("o "+key)
    lines.extend("v "+" ".join(format(x,".9g") for x in v) for v in pts)
    expected[key]=[pts,[tuple(int(i)+oi for i in f) for f in faces]]
    lines.extend("f "+" ".join(map(str,f)) for f in expected[key][1])
    objects[n]={"obj_group":key,"vertices":len(pts),"faces":len(faces),"vertex_f32_sha256":sha(f32(pts)),
                "original_rootflare_fields":fields(r,"trunk" if n=="TRUNK" else "root")}
    oi+=len(pts)
blob=("\n".join(lines)+"\n").encode("ascii")
actual={}
for row in blob.decode().splitlines():
    k,*fields=row.split(" ")
    if k=="#":continue
    if k=="o":
        name,=fields;assert name not in actual
        actual[name]=[[],[]]
    elif k=="v":actual[name][0].append(list(map(float,fields)))
    elif k=="f":actual[name][1].append(tuple(map(int,fields)))
    else:raise ValueError("unexpected OBJ statement")
assert list(actual)==list(expected)
for name,(v,f) in expected.items():
    assert f32(actual[name][0])==f32(v) and actual[name][1]==f
obj="Yoshino-R11-six-original-root-cages.obj"
r={"scope":"Exact static unmodified saved cages of one original trunk and six original root shoulders, separate parts.",
   "source_master_sha256":MASTER,"source_commit":baseline["master_commit"],
   "position_basis":"exact original Blender XYZ; no rotation, translation, scale, join, or invented terrain",
   "objects":objects,"contact_held_at_five_shoulders":True,"stored_triangle_quad_contacts":contacts,
   "graph_source_only":{"trunk":{"group":trunk_group,"ramp":r0,"crease_relax_clock_link_retained":True,"sha256":sha(j([ng0,sorted(lk0)]))},
                         "shared_six_shoulders":{"group":root_group,"expansion":r1,"vertical_guide":r2,"sha256":sha(j([ng1,sorted(lk1)]))}},
   "artifact":{"name":obj,"saved_obj_exact_position_and_polygon_readback":True,"bytes":len(blob),"sha256":sha(blob)},
   "no_claim":"No evaluation of Geometry Nodes, subdivision, whole root anatomy, contact through the timeline, soil, materials, view or app."}
dst=Path(sys.argv[3]);assert dst.is_dir() and not dst.is_symlink() and not any(dst.iterdir())
for p,b in [(dst/obj,blob),(dst/"six-root-cages.receipt.json",json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False,sort_keys=True).encode()+b"\n")]:
    with p.open("xb") as f:f.write(b)
    assert p.read_bytes()==b
