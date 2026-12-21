"""Offline extraction of exact saved '01 Woody organs' final absolute KeyBlocks.
python export_stored_wood_endpoints.py EXACT.blend audit_first_leader.py EMPTY_DIR
"""
import contextlib,hashlib,io,json,math,struct,sys
from pathlib import Path
import numpy as np

AUDIT="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
def sha(x):return hashlib.sha256(x).hexdigest()
def pack(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n").encode()
if sys.flags.optimize or len(sys.argv)!=4:raise SystemExit(__doc__)
q=Path(sys.argv[2]).read_bytes();assert sha(q)==AUDIT
g={}
with contextlib.redirect_stdout(io.StringIO()) as report:
    exec(compile(q,"<pinned original stored-cage audit>","exec"),g)
a=json.loads(report.getvalue());assert a["master_sha256"]==MASTER
P,U,L,B,O,I,S=(g[name] for name in ("p","ub","lb","nodes","offset","intr","lit"))
coll,=[b[-1] for b in g["blocks"] if b[0]==b"GR\0\0" and g["name"]("Collection",b[-1])=="GR01 Woody organs"]
assert not L(coll,"Collection","children") and not P("ID",coll+O("Collection","id"),"lib")
ids=[P("CollectionObject",a,"ob") for _,a in B(L(coll,"Collection","gobject"),"CollectionObject")]
assert len(ids)==len(set(ids))==1503
names=[g["targetid"](i)[2:] for i in ids];assert names[0]=="TRUNK" and len(set(names))==1503
# Preserve other pointer/SDNA dictionaries unchanged; narrow lookup scan only.
g["blocks"]=[b for b in g["blocks"] if b[0]==b"OB\0\0" and b[2] in set(ids)]
D=g["D"];data=g["data"];ptrs=g["ptrs"]
roles=[]; vst=[]; polygons=[]; global_min=np.full(3,np.inf);global_max=-global_min
held=[]; end_frames=[]; parts=0
for name in names:
    try:r=g["object_record"](name)
    except (AssertionError,ValueError,KeyError):
        held.append((name,"stored local object/basis provenance not admitted"));continue
    obj,m,v,e,f,mods,_=r
    k=U(P("Mesh",m,"key"))
    if k is None:
        held.append((name,"no exact absolute KeyBlocks"));continue
    assert not P("ID",k+O("Key","id"),"lib")
    assert I(k,"Key","type","h")==0 and I(k,"Key","elemsize")==12 and P("Key",k,"from")==P("Object",obj,"data")
    ks=list(B(L(k,"Key","block"),"KeyBlock"))
    assert len(ks)>=2 and all(I(h,"KeyBlock","totelem")==len(v) for _,h in ks)
    intervals=[I(h,"KeyBlock","pos","f") for _,h in ks]
    assert all(v>u for u,v in zip(intervals,intervals[1:]))
    kb=ks[-1][1];dptr=P("KeyBlock",kb,"data");blk=ptrs[dptr];assert blk[1]==12*len(v)
    xyz=np.frombuffer(data,dtype="<f4",count=3*len(v),offset=blk[-1]).reshape(-1,3)
    ad=U(P("Key",k,"adt"));assert ad and not L(ad,"AnimData","drivers") and not L(ad,"AnimData","nla_tracks")
    action=U(P("AnimData",ad,"action"));assert action and not P("ID",action+O("bAction","id"),"lib")
    assert I(action,"bAction","layer_array_num")==0
    (_,fcu),=list(B(L(action,"bAction","curves"),"FCurve"))
    assert S(U(P("FCurve",fcu,"rna_path")),64)=="eval_time"
    assert I(fcu,"FCurve","array_index")==0 and I(fcu,"FCurve","extend","h")==0
    assert not L(fcu,"FCurve","modifiers") and not P("FCurve",fcu,"driver")
    nk=I(fcu,"FCurve","totvert")
    assert nk>0 and not P("FCurve",fcu,"fpt")
    raw=U(P("FCurve",fcu,"bezt"))
    last=struct.unpack_from("<2f",data,raw+(nk-1)*D["BezTriple"][0]+O("BezTriple","vec")+12)
    assert all(math.isfinite(x) for x in last) and abs(last[1]-100*intervals[-1])<0.001
    assert np.isfinite(xyz).all() and np.ptp(xyz,axis=0).max()>1e-6
    # Preserve native stored polygons, not triangulated/rendered results.
    ofs=sum(x.shape[0] for x in vst)
    for face in f:
        assert 3<=len(face)<=255
        polygons.append((tuple(int(i)+ofs for i in face),parts))
    parts+=1;end_frames.append(last[0]);vst.append(xyz)
    lo=xyz.min(0);hi=xyz.max(0)
    global_min=np.minimum(global_min,lo);global_max=np.maximum(global_max,hi)
    roles.append({"source_object":name,"vertex_start_zero_based":ofs,"vertex_count":len(v),"polygon_count":len(f),
                  "last_saved_key":S(kb+O("KeyBlock","name"),64),"last_saved_key_xyz_sha256":sha(xyz.tobytes()),
                  "last_eval_time_control":[float(x) for x in last],"native_modifiers_not_run":mods})
assert len(held)+len(roles)==1503 and len(roles)>=9 and names[0]==roles[0]["source_object"]
assert set(f"B{i:02d}" for i in range(1,9))<={r["source_object"] for r in roles}
points=np.concatenate(vst).astype("<f4")
header=(f"ply\nformat binary_little_endian 1.0\ncomment Yoshino R11 exact saved wood KeyBlock endpoints; original XYZ\n"
        f"element vertex {len(points)}\nproperty float x\nproperty float y\nproperty float z\n"
        f"element face {len(polygons)}\nproperty list uchar int vertex_indices\nproperty ushort source_part\nend_header\n").encode()
xyz=points.tobytes()
fbytes=b"".join(struct.pack("<B"+"i"*len(face)+"H",len(face),*face,part) for face,part in polygons)
blob=header+xyz+fbytes
at=len(header);assert blob[at:at+len(xyz)]==xyz;at+=len(xyz)
for face,part in polygons:
    n=blob[at];at+=1
    assert n==len(face) and struct.unpack_from("<"+"i"*n+"H",blob,at)==(*face,part)
    at+=n*4+2
assert at==len(blob)
last=math.ceil(max(end_frames))
name="Yoshino-R11-wood-scaffold-saved-endpoints.ply"
put=Path(sys.argv[3]);assert put.is_dir() and not put.is_symlink() and not any(put.iterdir())
receipt={"scope":"Exact saved absolute shape-key endpoint coordinates and original stored topology of original woody collection only.",
         "source_master_sha256":MASTER,"source_commit":a["master_commit"],"source_collection":"01 Woody organs",
         "source_collection_count":len(names),"admitted_actors":len(roles),"held_actors":held,
         "original_xyz_bbox_scene_units":[global_min.tolist(),global_max.tolist()],
         "absolute_key_local_action_summary":{"latest_recorded_end_keyframe":max(end_frames),
             "first_integral_frame_after_latest_endpoint_control":last,
             "limit":"local absolute shape-key actions only; not actual modifier/visibility evaluation or a promised whole-scene frame"},
         "excluded":["nonmember fan collections","leaves","flowers","root-detail extras","bird","terrain",
                     "lattice/crown/deformation/wind/visibility/render and other live dependencies"],
         "artifact":{"name":name,"bytes":len(blob),"sha256":sha(blob),"points":len(points),"polygon_faces":len(polygons),
                     "exact_binary_f32_and_native_face_source_part_roundtrip":True},
         "source_parts_in_face_part_index_order":roles,"not_an_evaluated_pose_or_full_tree":True}
for n,b in ((name,blob),("wood-scaffold-saved-endpoints.receipt.json",pack(receipt))):
    p=put/n
    with p.open("xb") as f:f.write(b)
    assert p.read_bytes()==b
