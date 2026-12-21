"""Exact R11 saved secondary internodes; static resident laterals, no evaluation."""
from pathlib import Path
from collections import Counter
import hashlib
import re
import sys

assert __debug__ and len(sys.argv)==4
reader,wirepath,master=sys.argv[1:]
wire=Path(wirepath).read_bytes()
assert hashlib.sha256(wire).hexdigest()=="a4e55a15297b07de926bd61e636d947a1a27378c49b16935b0f185d614eb7ed8"
split=wire.decode().split("forest={}; cloud=[]",1)[0]
hook="oaddr=set(src);"
assert split.count(hook)==1
split=split.replace(hook,'core=list(src); lateral_collection=group(G["17 | Laterals in the light"]); laterals=[a for a in lateral_collection if a in O]; src=core+laterals; '+hook)
sys.argv=[sys.argv[0],reader,master]
exec(split)

def property_map(ob):
    addr=get("Object",ob,"id.properties")
    k,n,b=payload[addr]
    assert k=="IDProperty" and get(k,b,"type")==6
    a=get(k,b,"data.group")[0]; out={}
    while a:
        k,n,b=payload[a]; t=get(k,b,"type"); q=get(k,b,"name")
        assert q not in out
        if t==0:out[q]=payload[get(k,b,"data.pointer")][2].split(bytes(1),1)[0].decode()
        elif t==1:out[q]=get(k,b,"data.val")
        elif t==8:out[q]=unpack("d",b,layout(k,b,"data.val")[0])[0]
        a=get(k,b,"next")
    return out

def position(md):
    return np.frombuffer(layer(md,"vdata","position"),"<f4").reshape(-1,3)

def axis(p):
    q=np.array(p[:,[0,2,1]],"<f4",order="C",copy=True);q[:,2]*=np.float32(-1)
    return q

def inv(p):
    q=np.array(p[:,[0,2,1]],"<f4",order="C",copy=True);q[:,1]*=np.float32(-1)
    return q

assert (len(core),len(lateral_collection),len(laterals))==(2889,493,492)
excluded_ids=set(lateral_collection)-set(laterals)
assert len(excluded_ids)==1
excluded=[]
for c,a,i,n,b in blocks(master):
    if a in excluded_ids and c==b"OB":
        excluded.append((get("Object",b,"id.name")[2:],get("Object",b,"type")))
assert excluded==[("Acer | sheltered lateral fans",1)],excluded
parents={}
for a in core:
    name,ob=O[a]; p=prop(ob); uid=p["source_organ_id"]
    assert name=="Wood "+uid and uid not in parents
    md=meshes[get("Object",ob,"data")]
    v=position(md).astype(float)+get("Object",ob,"loc")
    ring=v.reshape(-1,16,3)
    center=ring.mean(1)
    parents[uid]=center

r,w=12,8
start=w*np.repeat(np.arange(r-1),w)
a=np.tile(np.arange(w),r-1); b=(a+1)%w
quads=np.column_stack((start+a,start+b,start+w+b,start+w+a))
caps=np.stack((np.arange(w-1,-1,-1),(r-1)*w+np.arange(w)))
expected_corners=np.r_[quads.ravel(),caps.ravel()]
expected_offsets=np.r_[4*np.arange(len(quads)+1),4*len(quads)+w,4*len(quads)+2*w]
def fan(p):return np.column_stack((np.full(len(p)-2,p[0]),p[1:-1],p[2:]))
tri=np.r_[quads[:,[0,1,2,0,2,3]].reshape(-1,3),fan(caps[0]),fan(caps[1])].astype("<u2")
assert tri.shape==(188,3)
SCOPE=("Original R11 secondary lateral meshes in original saved coordinates. Neutral independent supplement to resident core, "
       "before animated shape keys, Breeze, and Geometry Nodes. Not a dated scene, welded splice, footage or app asset.")
D={"asset":{"version":"2.0","generator":"Maple original resident lateral surfaces",
   "extras":{"scope":SCOPE,"source_collection":"17 | Laterals in the light","source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c","source_archive_sha256":MASTER,
   "compatible_source_core_study":"9e6715de1425be14e092fb7f4b8a475b12bf4279",
   "coordinate_contract":"Blender (x,y,z) to glTF (x,z,-y), metres; source float32 bits recoverable. All original source object transforms are identity.",
   "source_topology":"12 rings of 8 points; 88 ordered shaft quads then two authored eight-corner caps; triangle fans anchored at first original corner, no welding.",
   "source_fields":"_BARK_BIRTH and _BARK_LIGHT are original stored per-point FLOAT attributes, not output arena shaders or visible age. attachment_ring is stored authored source sampling metadata, not measured nearest geometric ring."}},
   "scene":0,"scenes":[{"name":"Original resident Maple laterals, static source","nodes":[]}],
   "nodes":[],"meshes":[],"accessors":[],"bufferViews":[],
   "materials":[{"name":"Neutral saved wood geometry","doubleSided":True,
                 "pbrMetallicRoughness":{"baseColorFactor":[.34,.25,.17,1.],"metallicFactor":0.,"roughnessFactor":.9}}]}
B=bytearray(tri.tobytes())
D["bufferViews"].append({"buffer":0,"byteOffset":0,"byteLength":len(B),"target":34963})
D["accessors"].append({"bufferView":0,"componentType":5123,"type":"SCALAR","count":tri.size})
pos_start=len(B)
rows=[];ranges=[];unique=set();sho=set();used_mesh=set();cols=[];src_hash=hashlib.sha256()
for ix,oid in enumerate(laterals):
    name,ob=O[oid]
    o=lambda k:get("Object",ob,k)
    p=property_map(ob); pid=p["source_parent_id"]; sid=p["source_node"]
    assert name==f"Lateral | {ix:04d} · {pid}" and pid in parents
    assert re.fullmatch(r"(?:[0-9a-f]{24}|art9b-[0-9a-f]{20})",sid),sid
    sho.add(sid)
    assert o("parent")==o("track")==0 and o("constraints")== (0,0)
    assert o("type")==1 and o("rotmode")==1 and o("loc")==o("dloc")==o("rot")==o("drot")== (0.,0.,0.)
    assert o("quat")==o("dquat")== (1.,0.,0.,0.) and o("size")==o("dscale")== (1.,1.,1.)
    assert o("parentinv")==tuple(np.eye(4).flat)
    mo=o("data"); assert mo not in used_mesh;used_mesh.add(mo)
    md=meshes[mo]
    assert get("Mesh",md,"key") and o("adt"),name
    v=position(md); assert v.shape==(96,3) and np.isfinite(v).all()
    e=np.frombuffer(layer(md,"edata",".edge_verts"),"<i4").reshape(-1,2)
    cv=np.frombuffer(layer(md,"ldata",".corner_vert"),"<i4")
    ce=np.frombuffer(layer(md,"ldata",".corner_edge"),"<i4")
    off=np.frombuffer(payload[get("Mesh",md,"poly_offset_indices")][2],"<i4")
    assert np.array_equal(cv,expected_corners) and np.array_equal(off,expected_offsets)
    assert len(e)==get("Mesh",md,"totedge")==184
    assert np.all((e>=0)&(e<len(v))) and np.all((ce>=0)&(ce<len(e)))
    end=np.roll(cv,-1);end[off[1:]-1]=cv[off[:-1]]
    assert np.array_equal(np.sort(e[ce],axis=1),np.sort(np.c_[cv,end],axis=1))
    assert np.array_equal(np.bincount(ce,minlength=len(e)),np.full(len(e),2))
    assert np.array_equal(np.bincount(ce,weights=np.where(cv<end,1,-1),minlength=len(e)),np.zeros(len(e)))
    assert len(np.unique(np.sort(e,axis=1),axis=0))==len(e)
    f=np.column_stack([np.frombuffer(layer(md,"vdata",k),"<f4") for k in ("bark_birth","bark_light")]).astype("<f4")
    assert f.shape==(96,2) and np.isfinite(f).all() and np.all((0<=f[:,1])&(f[:,1]<=1))
    lo,hi=p["extension_start"],p["extension_end"]
    assert 0<=lo<hi and np.all(f[:,0]>0)
    q=v.astype(float).reshape(r,w,3).mean(1)
    d=parents[pid]; assert 0<=p["attachment_ring"]<len(d) and 0<=p["attachment_along"]<=1
    x=d[:-1]; t=np.diff(d,axis=0)
    a0=np.clip(np.einsum("ij,ij->i",q[0]-x,t)/np.maximum(np.einsum("ij,ij->i",t,t),1e-30),0,1)
    gap=np.linalg.norm(x+t*a0[:,None]-q[0],axis=1)
    g=int(gap.argmin()); metres=float(gap[g]); assert metres<3e-7
    span=float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()); assert span>.04
    cp=v[tri].astype(float)
    area=np.linalg.norm(np.cross(cp[:,1]-cp[:,0],cp[:,2]-cp[:,0]),axis=1)
    assert np.isfinite(area).all() and np.all(area>0),name
    unique.add(pid);cols.append(v)
    for ar in (v,off,cv,f):
        src_hash.update(ar.tobytes())
    gp=axis(v); assert inv(gp).tobytes()==v.tobytes()
    pts=np.ascontiguousarray(np.c_[gp,f],dtype="<f4")
    byteoff=len(B)-pos_start;B.extend(pts.tobytes())
    ai=len(D["accessors"])
    for off0,typ in ((0,"VEC3"),(12,"SCALAR"),(16,"SCALAR")):
        obuf={"bufferView":1,"byteOffset":byteoff+off0,"componentType":5126,"count":len(v),"type":typ}
        if off0==0:obuf.update(min=gp.min(0).tolist(),max=gp.max(0).tolist())
        D["accessors"].append(obuf)
    meta={"source_parent_id":pid,"source_node":sid,"stored_attachment_along":p["attachment_along"],
          "stored_attachment_ring":p["attachment_ring"],"stored_station_index":p["station_index"],
          "stored_extension_start_end":[lo,hi],"raw_nearest_parent_segment_start_ring":g,
          "raw_nearest_parent_segment_fraction":float(a0[g]),"raw_base_to_parent_centerline_m":metres}
    D["scenes"][0]["nodes"].append(ix)
    D["nodes"].append({"name":name,"mesh":ix,"extras":meta})
    D["meshes"].append({"primitives":[{"attributes":{"POSITION":ai,"_BARK_BIRTH":ai+1,"_BARK_LIGHT":ai+2},
                                      "indices":0,"material":0,"mode":4}]})
    rows.append((v,f,meta))
    ranges.append((metres,span,lo,hi))
assert len(unique)==305
D["bufferViews"].append({"buffer":0,"byteOffset":pos_start,"byteLength":len(B)-pos_start,"byteStride":20,"target":34962})
D["buffers"]=[{"byteLength":len(B)}]
j=json.dumps(D,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
j+=b" "*((-len(j))%4)
out=struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(B),b"BIN\0")+B
assert struct.unpack_from("<4sII",out)==(b"glTF",2,len(out))
nl,jtype=struct.unpack_from("<I4s",out,12)
bl,btype=struct.unpack_from("<I4s",out,20+nl)
assert jtype==b"JSON" and btype==b"BIN\0" and len(out)==28+nl+bl
K=json.loads(out[20:20+nl]); raw=memoryview(out)[28+nl:]
assert bytes(raw[:pos_start])==tri.tobytes()
for ix,(v,f,meta) in enumerate(rows):
    no=K["nodes"][ix]
    assert no["extras"]==meta
    prim=K["meshes"][no["mesh"]]["primitives"][0]
    assert prim["mode"]==4 and prim["indices"]==0
    for ii,k in enumerate(["POSITION","_BARK_BIRTH","_BARK_LIGHT"]):
        a=K["accessors"][prim["attributes"][k]]
        b=K["bufferViews"][a["bufferView"]]
        assert (b["byteStride"],a["componentType"],a["count"],a["type"])==(20,5126,96,"VEC3" if ii==0 else "SCALAR")
        shape=(96,3) if ii==0 else (96,)
        p=np.ndarray(shape,dtype="<f4",buffer=raw,offset=a["byteOffset"]+b["byteOffset"],
                     strides=(20,4) if ii==0 else (20,))
        assert (inv(p) if ii==0 else p).tobytes()==(v if ii==0 else f[:,ii-1]).tobytes()
C=np.concatenate(cols); R=np.array(ranges)
receipt={"scope":SCOPE,"source_archive_sha256":MASTER,
 "source_author_record_compared_to_read":"Native R11 cold receipt recorded 492 lateral meshes, 305 parents and 94,464 stored point scalars",
 "original_core_study":D["asset"]["extras"]["compatible_source_core_study"],
 "excluded_aggregate_collection_mesh":excluded[0][0],"original_actors":len(rows),"distinct_source_node_ids":len(sho),"declared_core_parents":len(unique),
 "vertices":len(C),"stored_polygons":90*len(rows),"derived_triangles":len(tri)*len(rows),"degenerate_triangles":0,
 "exact_saved_bark_point_scalars":2*len(C),"source_arrays_sha256":src_hash.hexdigest(),
 "source_bounds_blender_m":[C.min(0).tolist(),C.max(0).tolist()],
 "raw_base_to_declared_parent_centerline_m":{"count":len(rows),"maximum":float(R[:,0].max()),"median":float(np.median(R[:,0]))},
 "saved_lateral_centerline_length_m":[float(R[:,1].min()),float(R[:,1].max())],
 "stored_extension_start_end_outer_range":[float(R[:,2].min()),float(R[:,3].max())],
 "native_evaluated":False,"rendered":False,"surface_splices_or_welds_checked":False,
 "glb_sha256":hashlib.sha256(out).hexdigest(),"glb_bytes":len(out)}
print(json.dumps(receipt,indent=2,allow_nan=False,ensure_ascii=False),file=sys.stderr)
sys.stdout.buffer.write(out)
