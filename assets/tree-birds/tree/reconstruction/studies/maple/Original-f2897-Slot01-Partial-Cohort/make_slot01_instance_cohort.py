"""Neutral GPU-instanced cohort from already-captured original Maple f2897 numerics."""
import hashlib,json,struct,sys,zipfile
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

assert __debug__ and len(sys.argv)==5
npz,cap,proto,material=map(Path,sys.argv[1:])
def H(x):return hashlib.sha256(x).hexdigest()
def pinned(p,digest,limit):
    assert 0<p.stat().st_size<=limit
    b=p.read_bytes();assert H(b)==digest
    return b
NPZ="e014510d5e76ab9406cb438becdf2d0fdb03b17bea44e919d48df0e51487767d"
CAP="03af63092df0113f55cfa1b2fbe510cc93e8a22911026fe462292e0abd0c1aff"
PROTO="b48a81b4658207c9b2da552c0c148c5db3506b042ca86222a1b5931898a8662c"
MATERIAL="1eff0ae2c86dbe06dd7938e6f85046e4402a07e79e1977107452a3d18e3e173a"
pinned(npz,NPZ,260539)
j=json.loads(pinned(cap,CAP,938812))
pinned(proto,PROTO,67157)
mj=json.loads(pinned(material,MATERIAL,9985))
assert j["frame"]==mj["adult_summer_inventory_frame"]==2897
assert j["source_name"]==mj["source_prototype"]=="Leaf · seven lobes · 01"
assert j["numeric_source_includes_transforms_sha256"]==NPZ and j["detached_source_geometry_sha256"]==PROTO
assert j["archive_sha256"]==mj["input_sha256"]=="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
def load(p,shape):
    with zipfile.ZipFile(p) as z:
        q=z.infolist()
        assert len(q)==len(shape) and {x.filename for x in q}=={k+".npy" for k in shape}
        assert all(0<x.file_size<=1024**2 for x in q) and sum(x.file_size for x in q)<=1024**2
    with np.load(p,allow_pickle=False) as f:
        out={k:f[k] for k in shape}
    assert all(out[k].shape==v[0] and out[k].dtype==np.dtype(v[1]) for k,v in shape.items())
    return out
spec={"xyz":((3965,3),"<f4"),"tri":((7006,3),"<i4"),"mat":((7006,),"<i4")}
v=load(npz,{**spec,"inventory_instances":((1727,4,4),"<f8"),"portrait_instances":((1727,4,4),"<f8")})
standalone=load(proto,spec)
assert all(v[k].tobytes()==standalone[k].tobytes() for k in spec)
K=j["layers"]["ViewLayer"]["keys"]
owners=j["layers"]["ViewLayer"]["by_owner"]
assert j["layers"]["ViewLayer"]["occurrences"]==len(K)==1727 and len(owners)==6 and sum(owners.values())==1727
assert len({(k,tuple(r)) for k,r in K})==1727 and all(k in owners and len(r)==8 and all(isinstance(n,int) for n in r) for k,r in K)
assert j["layers"]["Maple portrait · first fork to crown"]["keys"]==K
orig=v["inventory_instances"]; other=v["portrait_instances"]
assert np.isfinite(orig).all() and np.array_equal(orig[:,3],np.repeat([[0,0,0,1]],len(orig),axis=0))
assert np.max(np.abs(orig-other))<1e-5
# Right-handed (x,y,z) -> (x,z,-y). Basis and world receive the same change.
A=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
xyz=v["xyz"]@A.T;assert np.isfinite(xyz).all()
B=orig[:,:3,:3];M=A@B@A.T; T=orig[:,:3,3]@A.T
S=np.linalg.norm(M,axis=1); assert (S>0).all()
Q=M/S[:,None,:]
orth=float(np.max(np.abs(Q.transpose(0,2,1)@Q-np.eye(3))))
det=np.linalg.det(Q)
# Reject shear/reflection; admit only tiny drift compatible with saved floats.
assert orth<=3e-7 and float(np.min(det))>=1-3e-7 and float(np.max(det))<=1+3e-7
u,_,v0=np.linalg.svd(Q); rigid=u@v0
assert (np.linalg.det(rigid)>0).all()
qu=Rotation.from_matrix(rigid).as_quat().astype("<f4")
tr=np.ascontiguousarray(T,dtype="<f4");sc=np.ascontiguousarray(S,dtype="<f4")
draw=Rotation.from_quat(qu.astype(float)).as_matrix()*sc[:,None,:]
ae=float(np.max(np.abs(draw-M)));te=float(np.max(np.abs(tr-T)))
bound=float(np.max(np.sum(np.abs(draw-M)*np.abs(xyz).max(0)[None,None,:],axis=2)+np.abs(tr-T)))
assert ae<2e-7 and te<2e-6 and bound<2e-6

D={"asset":{"version":"2.0","generator":"Maple exact archived summer slot01 cohort",
 "extras":{"scope":"Partial f2897 Maple slot01 cohort only, 1727 of 49015 leaf-bank occurrences. No tree/wood, attachment, shader, rendered or mobile performance claim.",
           "native_archive_commit":j["native_master_commit"],"native_archive_sha256":j["archive_sha256"],
           "numeric_capture_sha256":NPZ,"identity_capture_sha256":CAP,"prototype_capture_sha256":PROTO,
           "author_main_frame":2897,"native_layer":"ViewLayer","original_prototype":j["source_name"],
           "native_material_names_unpaired":list(mj["source_materials"]),
           "native_material_slot_contract":"Numeric triangle slots retained; archived material dictionary is name-sorted, so its names are not asserted in slot order."}},
 "scene":0,"scenes":[{"name":"Partial original slot01 occurrences, not whole Maple","nodes":[0]}],
 "nodes":[],"meshes":[],"materials":[],"accessors":[],"bufferViews":[],
 "extensionsUsed":["EXT_mesh_gpu_instancing"],"extensionsRequired":["EXT_mesh_gpu_instancing"]}
bb=bytearray()
def view(b,target=None,align=4):
    bb.extend(bytes((-len(bb))%align));at=len(bb);bb.extend(b)
    v={"buffer":0,"byteOffset":at,"byteLength":len(b)}
    if target:v["target"]=target
    i=len(D["bufferViews"]);D["bufferViews"].append(v);return i
def add(a,ct,ty,target=None,limits=False):
    w={"bufferView":view(a.tobytes(),target),"componentType":ct,"type":ty,"count":len(a)}
    if limits:w.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    i=len(D["accessors"]);D["accessors"].append(w);return i
pos=add(np.ascontiguousarray(xyz,"<f4"),5126,"VEC3",34962,True)
tri=v["tri"];assert np.min(tri)==0 and np.max(tri)<len(xyz)
splits=[];draws=[]
for s in (0,1,3):
    p=np.ascontiguousarray(tri[v["mat"]==s].ravel(),"<u2")
    splits.append(int(len(p)//3))
    idx=add(p,5123,"SCALAR",34963)
    q=len(D["materials"])
    D["materials"].append({"name":f"Neutral, captured native numeric slot {s}","doubleSided":True,
                           "pbrMetallicRoughness":{"baseColorFactor":[.46,.46,.46,1.],"metallicFactor":0.,"roughnessFactor":.9}})
    draws.append({"attributes":{"POSITION":pos},"indices":idx,"material":q,"mode":4,"extras":{"native_material_slot":s}})
assert splits==[294,6624,88]
D["meshes"].append({"name":"One original evaluated slot01 shared leaf prototype","primitives":draws})
T0=add(tr,5126,"VEC3"); R0=add(qu,5126,"VEC4"); S0=add(sc,5126,"VEC3")
mview=view(np.ascontiguousarray(orig,dtype="<f8").tobytes(),align=8)
D["nodes"].append({"name":"1727 archived original adult-summer slot01 occurrences","mesh":0,
 "extensions":{"EXT_mesh_gpu_instancing":{"attributes":{"TRANSLATION":T0,"ROTATION":R0,"SCALE":S0}}},
 "extras":{"archival_blender_world_matrices":{"bufferView":mview,"matrix_layout":"little-endian float64 row-major 4x4","matrix_count":1727},
           "identity_layout":["source_owner_name","native_persistent_occurrence_tuple"],"instance_identity":K,
           "instance_identity_note":"Keys order equals TRS accessor and archival matrix order. This is occurrence identity, not a branch seating ID."}})
bb.extend(bytes((-len(bb))%4));D["buffers"]=[{"byteLength":len(bb)}]
js=json.dumps(D,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
js+=b" "*((-len(js))%4)
out=struct.pack("<4sII",b"glTF",2,28+len(js)+len(bb))+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(bb),b"BIN\0")+bb
de=json.loads(out[20:20+len(js)])
raw=memoryview(out)[28+len(js):]
def check_view(i):
    vv=de["bufferViews"][i]
    return raw[vv["byteOffset"]:vv["byteOffset"]+vv["byteLength"]]
assert check_view(mview)==orig.tobytes()
assert de["nodes"][0]["extras"]["instance_identity"]==K
for i,x in [(T0,tr),(R0,qu),(S0,sc)]:
    assert check_view(de["accessors"][i]["bufferView"])==x.tobytes()
receipt={"scope":D["asset"]["extras"]["scope"],"native_archive_sha256":j["archive_sha256"],"frame":2897,
 "view_layer":"ViewLayer","original_prototype":j["source_name"],"native_matrix_npz_sha256":NPZ,"instance_identity_json_sha256":CAP,
 "evaluated_prototype_npz_sha256":PROTO,"prototype_geometry_bytes_match_prior_capture":True,"instance_count":len(K),
 "adult_summer_leaf_bank_reference_occurrences":49015,"percent_of_adult_summer_leaf_bank":len(K)/49015*100,
 "shared_prototype_vertices":len(xyz),"shared_prototype_triangles":len(tri),"original_slot_triangle_counts":dict(zip((0,1,3),splits)),
 "owners":owners,"archive_matrices_sha256":H(orig.tobytes()),"maximum_normalized_basis_nonorthogonality":orth,
 "max_render_matrix_component_difference":ae,"max_render_translation_component_difference_m":te,
 "worst_coordinate_roundoff_bound_m":bound,"glb_bytes":len(out),"glb_sha256":H(out)}
print(json.dumps(receipt,ensure_ascii=False,indent=2,allow_nan=False),file=sys.stderr)
sys.stdout.buffer.write(out)
