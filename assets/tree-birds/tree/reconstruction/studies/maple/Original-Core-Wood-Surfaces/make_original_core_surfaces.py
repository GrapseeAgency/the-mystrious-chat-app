"""Neutral static GLB of the exact R11 resident core's stored surface meshes."""
import gzip
import hashlib
import io
import re
import struct
import sys
from collections import Counter
from pathlib import Path

assert __debug__ and len(sys.argv) == 4
reader, wire_path, master = sys.argv[1:]
wire = Path(wire_path).read_bytes()
assert hashlib.sha256(wire).hexdigest() == "a4e55a15297b07de926bd61e636d947a1a27378c49b16935b0f185d614eb7ed8"
# Execute only the two pinned, established SDNA readers and the wire collection
# resolver. No part of the wire geometry/export is executed.
sys.argv = [sys.argv[0], reader, master]
exec(wire.decode("utf-8").split("forest={}; cloud=[]", 1)[0])

getobj = lambda b, k: get("Object", b, k)
getmesh = lambda b, k: get("Mesh", b, k)
S = "Static source: raw R11 resident core wood meshes, not date-specific or evaluated. No laterals, annual extensions, root meshes, foliage, terrain, materials, welding, render, or app."
D = {"asset":{"version":"2.0","generator":"Maple R11 original resident wood surfaces",
      "extras":{"scope":S,"source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c",
      "source_archive_sha256":MASTER,"source_collection":"Source woody axes",
      "coordinate_contract":"Exact local float32 bits and separate source object translation; Blender (x,y,z) to glTF (x,z,-y), metres",
      "loop_contract":"For r rings with k=0..15 and i=0..r-2, i-major side quads are [16*i+k,16*i+(k+1)%16,16*(i+1)+(k+1)%16,16*(i+1)+k]; then base loop [15..0] and last loop [16*(r-1)..16*r-1]. Stored ordered face vertex loops follow these exact templates. Each polygon uses a triangle fan anchored on its first vertex. All zero-area triangles retained. Original edge index ordering not serialized."}},
     "scene":0,"scenes":[{"name":"Original Maple resident core wood surfaces","nodes":[]}],
     "nodes":[],"meshes":[],"materials":[{"name":"Neutral geometry, no bark shader","doubleSided":True,
      "pbrMetallicRoughness":{"baseColorFactor":[.34,.25,.17,1.],"metallicFactor":0.,"roughnessFactor":.9}}],
     "accessors":[],"bufferViews":[],"buffers":[]}
def axis(a):
    b=np.array(a[..., [0,2,1]],"<f4",order="C",copy=True)
    b[...,2]*=np.float32(-1)
    return b

def inv(a):
    b=np.array(a[..., [0,2,1]],"<f4",order="C",copy=True)
    b[...,1]*=np.float32(-1)
    return b

def fan(p):
    nn=len(p)
    return np.column_stack((np.full(nn-2,p[0]),p[1:-1],p[2:]))

def geometry(r):
    start=16*np.repeat(np.arange(r-1),16)
    a=np.tile(np.arange(16),r-1)
    b=(a+1)%16
    quad=np.column_stack((start+a,start+b,start+16+b,start+16+a))
    caps=np.stack((np.arange(15,-1,-1),16*(r-1)+np.arange(16)))
    poly=np.r_[quad.ravel(),caps.ravel()]
    off=np.r_[4*np.arange(len(quad)+1),4*len(quad)+16,4*len(quad)+32]
    tri=np.r_[quad[:,[0,1,2,0,2,3]].reshape(-1,3),fan(caps[0]),fan(caps[1])]
    assert 16*r <= 65536
    return poly,off,tri.astype("<u2")

topo={}
rows=[]
parents={}
src_hash=hashlib.sha256()
caps_dev=0.
totals=Counter()
world_min=np.full(3,np.inf)
world_max=np.full(3,-np.inf)
seen_mesh=set()
for index,oid in enumerate(src):
    name,ob=O[oid]
    p=prop(ob)
    uid=p["source_organ_id"]
    pid=p["source_parent_id"]
    assert name=="Wood "+uid and re.fullmatch(r"(?:[0-9a-f]{24}|art9b-[0-9a-f]{20})",uid) and uid not in parents
    assert not pid or re.fullmatch(r"(?:[0-9a-f]{24}|art9b-[0-9a-f]{20})",pid)
    parents[uid]=pid
    assert getobj(ob,"track")==0 and getobj(ob,"rotmode")==1
    assert getobj(ob,"quat")==getobj(ob,"dquat")== (1.,0.,0.,0.)
    assert getobj(ob,"parentinv")==tuple(np.eye(4).flat)
    a=getobj(ob,"data")
    assert a not in seen_mesh
    seen_mesh.add(a)
    md=meshes[a]
    v=np.frombuffer(layer(md,"vdata","position"),"<f4").reshape(-1,3)
    e=np.frombuffer(layer(md,"edata",".edge_verts"),"<i4").reshape(-1,2)
    cv=np.frombuffer(layer(md,"ldata",".corner_vert"),"<i4")
    ce=np.frombuffer(layer(md,"ldata",".corner_edge"),"<i4")
    off=np.frombuffer(payload[getmesh(md,"poly_offset_indices")][2],"<i4")
    n=len(v)
    assert n%16==0 and n==getmesh(md,"totvert") and 2<=n//16<=4096
    assert len(e)==getmesh(md,"totedge") and len(cv)==len(ce)==getmesh(md,"totloop")
    assert len(off)==1+getmesh(md,"totpoly") and np.isfinite(v).all()
    r=n//16
    if r not in topo:
        topo[r]=geometry(r)
    exact_cv,exact_off,t=topo[r]
    assert np.array_equal(cv,exact_cv) and np.array_equal(off,exact_off)
    assert np.all((e>=0)&(e<n)) and np.all((ce>=0)&(ce<len(e)))
    end=np.roll(cv,-1)
    end[off[1:]-1]=cv[off[:-1]]
    assert np.array_equal(np.sort(e[ce],axis=1),np.sort(np.c_[cv,end],axis=1))
    # All original undirected edges appear exactly twice, in opposite directions.
    assert np.array_equal(np.bincount(ce,minlength=len(e)),np.full(len(e),2))
    assert np.array_equal(np.bincount(ce,weights=np.where(cv<end,1,-1),minlength=len(e)),np.zeros(len(e)))
    assert len(np.unique(np.sort(e,axis=1),axis=0))==len(e)
    loc=np.array(getobj(ob,"loc"),"<f4")
    assert np.isfinite(loc).all()
    w=v.astype(float)+loc
    np.minimum(world_min,w.min(0),out=world_min)
    np.maximum(world_max,w.max(0),out=world_max)
    x=v[t].astype(float)
    cr=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
    ar=np.linalg.norm(cr,axis=1)
    assert np.isfinite(ar).all() and (ar>0).any(),uid
    zero=int(np.sum(ar==0))
    rings=v.reshape(r,16,3)
    ringzero=np.all(rings==rings[:,:1],axis=(1,2))
    assert not ringzero[:-1].any()
    totals.update(vertices=n,edges=len(e),polygons=len(off)-1,quads=len(off)-3,caps=2,
       corners=len(cv),triangles=len(t),zero_triangles=zero,actors_with_zero_triangles=bool(zero),
       zero_terminal_rings=int(ringzero[-1]))
    for start in (-28,-14):
       xx=x[start:start+14] if start==-28 else x[start:]
       vv=cr[start:start+14] if start==-28 else cr[start:]
       nn=np.linalg.norm(vv,axis=1); mm=int(nn.argmax())
       if nn[mm]>0:
          vr=vv[mm]
          assert (vv@vr).min()>=-1e-24
          caps_dev=max(caps_dev,float(np.abs((xx[:,1]-xx[0,0])@vr).max()/nn[mm]))
    # Ordered digest of exact source point, translation, offset and corner arrays.
    src_hash.update(uid.encode("ascii")+bytes(1)+struct.pack("<II",n,len(cv)))
    for value in (v,loc,off,cv):
        src_hash.update(value.tobytes())
    rows.append((uid,pid,p.get("attachment_along"),r,v,loc))
root="1c73bbb2b483902c68e1709e"
assert [x for x,p in parents.items() if not p]==[root]
for uid in parents:
    walk=set()
    while uid:
        assert uid not in walk and uid in parents
        walk.add(uid);uid=parents[uid]
    assert root in walk
assert len(rows)==2889 and len(topo)>1
assert dict(totals)==dict(vertices=516480,edges=986736,polygons=476034,quads=470256,caps=5778,
 corners=1973472,triangles=1021404,zero_triangles=26901,actors_with_zero_triangles=848,zero_terminal_rings=757)
assert caps_dev<0.000001
assert np.array_equal(world_min,[-2.0998549461364746,-2.4867403507232666,-0.008342325687408447])
assert np.array_equal(world_max,[1.9656332731246948,2.0652854442596436,3.7986631393432617])

def view(o,n,target):
    i=len(D["bufferViews"])
    D["bufferViews"].append({"buffer":0,"byteOffset":o,"byteLength":n,"target":target})
    return i

def acc(**a):
    i=len(D["accessors"]);D["accessors"].append(a);return i

B=bytearray()
P=[]
for *_,v,loc in rows:
    p=axis(v);assert inv(p).tobytes()==v.tobytes()
    off=len(B);B.extend(p.tobytes())
    P.append((off,p))
position_view=view(0,len(B),34962)
ix={}
for r,(_,_,t) in sorted(topo.items()):
    B.extend(bytes((-len(B))%4))
    o=len(B);B.extend(t.tobytes())
    ix[r]=acc(bufferView=view(o,t.nbytes,34963),count=t.size,componentType=5123,type="SCALAR")
for i,((uid,pid,along,r,v,loc),(off,p)) in enumerate(zip(rows,P)):
    pos=acc(bufferView=position_view,byteOffset=off,count=len(p),componentType=5126,
            type="VEC3",min=p.min(0).tolist(),max=p.max(0).tolist())
    D["scenes"][0]["nodes"].append(i)
    D["nodes"].append({"name":"Wood "+uid,"mesh":i,"translation":axis(loc).tolist(),
                       "extras":{"source_organ_id":uid,"source_parent_id":pid or None,
                                 "attachment_along":along,"source_ring_count":r}})
    D["meshes"].append({"primitives":[{"attributes":{"POSITION":pos},
                                      "indices":ix[r],"material":0,"mode":4}]})
B.extend(bytes((-len(B))%4));D["buffers"]=[{"byteLength":len(B)}]
j=json.dumps(D,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
j+=b" "*((-len(j))%4)
glb=(struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+
     struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(B),b"BIN\0")+B)
buf=io.BytesIO()
with gzip.GzipFile(filename="",fileobj=buf,mode="wb",compresslevel=9,mtime=0) as z:
    z.write(glb)
packet=buf.getvalue()

# Round-trip serialized bytes against original arrays with an independent GLB accessor read.
rd=gzip.decompress(packet)
assert rd==glb
assert struct.unpack_from("<4sII",rd)==(b"glTF",2,len(rd))
sz,jtype=struct.unpack_from("<I4s",rd,12)
bl,btype=struct.unpack_from("<I4s",rd,20+sz)
assert jtype==b"JSON" and btype==b"BIN\0" and len(rd)==28+sz+bl
K=json.loads(rd[20:20+sz]);rb=memoryview(rd)[28+sz:]
assert K["scenes"][0]["nodes"]==list(range(len(rows))) and len(K["nodes"])==len(rows)
def decode(i,dtype,n,t):
    a=K["accessors"][i]
    bv=K["bufferViews"][a["bufferView"]]
    o=a.get("byteOffset",0); start=bv["byteOffset"]+o; typ=np.dtype(dtype)
    assert a["type"]==t and a["count"]==n and 0<=o<=bv["byteLength"]-n*typ.itemsize
    assert a["componentType"]==(5126 if t=="VEC3" else 5123)
    return np.frombuffer(rb,dtype,n,start)
for i,(uid,pid,along,r,v,loc) in enumerate(rows):
    node=K["nodes"][i]; primitive=K["meshes"][node["mesh"]]["primitives"][0]
    assert node["extras"]=={"source_organ_id":uid,"source_parent_id":pid or None,
                            "attachment_along":along,"source_ring_count":r}
    pp=decode(primitive["attributes"]["POSITION"],np.dtype(("<f4",(3,))),len(v),"VEC3")
    assert inv(pp).tobytes()==v.tobytes()
    assert inv(np.array(node["translation"],"<f4")).tobytes()==loc.tobytes()
    t=topo[r][2]
    assert primitive["mode"]==4 and decode(primitive["indices"],"<u2",t.size,"SCALAR").tobytes()==t.tobytes()
receipt={"scope":S,"source_commit":D["asset"]["extras"]["source_commit"],"original_archive_sha256":MASTER,
 "source_ordered_point_translation_offsets_corner_sha256":src_hash.hexdigest(),
 "actors":len(rows),"root_organ_id":root,"fully_collapsed_actors":0,"face_templates":len(topo),
 **dict(totals),"nonzero_area_triangles":totals["triangles"]-totals["zero_triangles"],
 "authored_bounds_blender_m":[world_min.tolist(),world_max.tolist()],
 "largest_cap_planarity_deviation_m":caps_dev,"glb_bytes":len(glb),"glb_sha256":hashlib.sha256(glb).hexdigest(),
 "gzip_bytes":len(packet),"gzip_sha256":hashlib.sha256(packet).hexdigest(),
 "source_positions_translations_triangle_indices_roundtrip":"exact",
 "surface_welding_checked":False,"rendered":False,"native_evaluated":False}
print(json.dumps(receipt,indent=2,allow_nan=False),file=sys.stderr)
sys.stdout.buffer.write(packet)
