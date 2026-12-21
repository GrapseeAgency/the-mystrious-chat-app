"""Original Maple core wood scaffold measured from stored 16-vertex surface rings."""
from pathlib import Path
import hashlib,json,collections,sys
MASTER="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
READER="3922571a4317bacdc4b73fb98eb02674e798713f3a798c7303626e20e623665d"
SCOPE=("Exact resident original Maple Source woody axes, before shape keys and modifiers. "
       "Neutral GLB line scaffold with original ring centers and measured section radii, not source surface skin "
       "or date-specific evaluated scene. No appended anatomy, welded links, foliage, season, render or app.")
reader,master=sys.argv[1:3]
with open(master,"rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==MASTER
raw=Path(reader).read_bytes()
assert hashlib.sha256(raw).hexdigest()==READER
base=raw.decode("utf-8")
exec(base[:base.index('import pathlib,hashlib')])
ddl,order=dna(next(d for c,a,i,n,d in blocks(master) if c==b'DNA1'))
exec(base[base.index("def layout"):base.index("ds=[(c,a,i,n,d) for c,a,i,n,d in ds if c!=b'DNA1']")])
G={}; O={}; M={}; raw={}
for c,a,i,n,b in blocks(master):
 k=order[i]
 if c==b'OB' and k=="Object":
  name=get(k,b,"id.name")[2:]
  if name.startswith(("Wood ","Lateral |","Acer | annual wood","Acer | buttress","Acer | hidden root")):O[a]=(name,b)
 if c==b'ME' and k=="Mesh": M[a]=(get(k,b,"id.name")[2:],get(k,b,"totvert"),get(k,b,"key"))
 if c==b'GR' and k=="Collection":
  name=get(k,b,"id.name")[2:]
  if "Source woody" in name or "Annual extensions" in name or "Laterals in the light" in name:G[name]=get(k,b,"gobject")
 if c==b'DATA' and k=="CollectionObject":raw[a]=(get(k,b,"ob"),get(k,b,"next"))
def group(x):
 a,b=x;rr=[]
 while a:
  o,a=raw[a];rr.append(o)
 return rr
src=group(G["Source woody axes"])
assert len(src)==2889
for a in src:
 b=O[a][1]
 assert all(get("Object",b,s)==v for s,v in {"rot":(0.,0.,0.),"size":(1.,1.,1.),
  "dloc":(0.,0.,0.),"drot":(0.,0.,0.),"dscale":(1.,1.,1.),"constraints":(0,0),"parent":0}.items())

# Retain only original core object/mesh-attached data; never linked image or graph payloads.
import numpy as np
oaddr=set(src); maddr={get("Object",O[a][1],"data") for a in src}
payload={};meshes={}
active=False
for code,a,ss,n,d in blocks(master):
 k=order[ss]
 if code!=b'DATA':
    active=a in oaddr or a in maddr
    if code==b'ME' and a in maddr:meshes[a]=d
 elif active:
    old=payload.get(a)
    assert old is None or old[2]==d
    payload[a]=(k,n,d)
def prop(d):
    p=get("Object",d,"id.properties")
    if not p:return {}
    k,n,b=payload[p];assert k=="IDProperty" and get(k,b,"type")==6
    p,end=get(k,b,"data.group");o={}
    while p:
        k,n,b=payload[p];t=get(k,b,"type");key=get(k,b,"name")
        if key in ("source_organ_id","source_parent_id","attachment_along","kind"):
            if t==0:o[key]=payload[get(k,b,"data.pointer")][2].split(b"\0",1)[0].decode()
            elif t==1:o[key]=get(k,b,"data.val")
            elif t==8:o[key]=unpack("d",b,layout(k,b,"data.val")[0])[0]
        p=get(k,b,"next")
    return o
def layer(md,group,label):
    p=get("Mesh",md,group+".layers");kind,n,b=payload[p]
    assert kind=="CustomDataLayer"
    w=ddl[kind][2]
    for i in range(n):
        t=b[w*i:w*(i+1)]
        if get(kind,t,"name")==label:return payload[get(kind,t,"data")][2]
    raise ValueError((group,label))
forest={}; cloud=[]; ring_rows=collections.Counter()
for a in src:
    name,ob=O[a];P=prop(ob)
    uid=P["source_organ_id"];assert name=="Wood "+uid and uid not in forest
    m=meshes[get("Object",ob,"data")]
    loc=np.array(get("Object",ob,"loc"),float)
    v=np.frombuffer(layer(m,"vdata","position"),dtype="<f4").reshape(-1,3).astype(float)+loc
    assert len(v)%16==0
    edges=np.frombuffer(layer(m,"edata",".edge_verts"),dtype="<i4").reshape(-1,2)
    count=len(v)//16
    observed={tuple(sorted(e)) for e in edges.tolist()}
    expected={tuple(sorted((16*i+k,16*i+(k+1)%16))) for i in range(count) for k in range(16)}
    expected|={(16*i+k,16*(i+1)+k)for i in range(count-1)for k in range(16)}
    assert observed==expected and len(edges)==len(expected)
    rings=v.reshape(-1,16,3)
    center=rings.mean(1)
    rad=np.linalg.norm(rings-center[:,None,:],axis=2).max(1)
    length=float(np.linalg.norm(np.diff(center,axis=0),axis=1).sum())
    forest[uid]=(P,center,rad,length)
    cloud.append(v);ring_rows[len(center)]+=1

roots=[k for k,v in forest.items() if not v[0]["source_parent_id"]]
assert roots==["1c73bbb2b483902c68e1709e"] and sum(map(len,cloud))==516480
root=roots[0]
names=list(forest); index={k:i for i,k in enumerate(names)}
D={"asset":{"version":"2.0","generator":"Maple original core wire scaffold",
   "extras":{"scope":SCOPE,"source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c","source_archive_sha256":MASTER,
    "source_collection":"Source woody axes","coordinate_contract":"Blender original world (x,y,z) to glTF (x,z,-y), metres",
    "metadata_layout":["original_wood_id","parent_actor_index_or_minus_one","authored_parent_along","first_ring","ring_count"],
    "radius_contract":"_WOOD_RADIUS is the largest actual center-to-point distance of each 16-vertex original ring; metres."}},
   "scene":0,"scenes":[{"name":"Original resident Maple core wood wire scaffold","nodes":[0]}],
   "nodes":[{"name":"All 2889 original core axes","mesh":0}],"meshes":[],"accessors":[],"bufferViews":[],
   "materials":[{"name":"Neutral source axis","pbrMetallicRoughness":{"baseColorFactor":[.34,.25,.17,1.],
                                                                    "metallicFactor":0.,"roughnessFactor":.9}}]}
rows=[];px=[];rx=[];ix=[];ed=[];gaps=[];counter=0
for uid in names:
 P,c,r,len0=forest[uid]; q=P["source_parent_id"]
 visited={uid};k=q
 while k:
    assert k not in visited and k in forest
    visited.add(k); k=forest[k][0]["source_parent_id"]
 assert root in visited
 if q:
    _,w,rad,_=forest[q]; a0=w[:-1]; d=np.diff(w,axis=0)
    l2=np.einsum("ij,ij->i",d,d)
    u=np.clip(np.einsum("ij,ij->i",c[0]-a0,d)/np.maximum(l2,1e-30),0,1)
    dist=np.linalg.norm(a0+u[:,None]*d-c[0],axis=1);j=int(dist.argmin())
    gap=float(dist[j]); allowed=(1-u[j])*rad[j]+u[j]*rad[j+1]+r[0]
    assert gap<=allowed+.00025,(uid,gap,allowed)
    gaps.append(gap)
 first=counter; count=len(c);counter+=count
 n=first+np.arange(count-1)
 ed.extend(np.column_stack((n,n+1)).ravel().tolist())
 px.extend(c[:,[0,2,1]]*[1.,1.,-1.])
 rx.extend(r.tolist())
 ix.extend([index[uid]]*count)
 rows.append([uid,index[q] if q else -1,P.get("attachment_along"),first,count])
assert counter==32280 and len(gaps)==2888
P=np.ascontiguousarray(px,dtype="<f4")
R=np.ascontiguousarray(rx,dtype="<f4")
I=np.ascontiguousarray(ix,dtype="<f4")
E=np.ascontiguousarray(ed,dtype="<u2")
assert len(E)==2*(32280-2889) and np.isfinite(P).all() and (R>=0).all()
assert all((r[:-1]>0).all() for _,_,r,_ in forest.values())
assert int(np.count_nonzero(R==0))==757
D["meshes"]=[{"name":"Original source ring centerlines",
 "primitives":[{"mode":1,"indices":3,"material":0,"attributes":{"POSITION":0,"_WOOD_RADIUS":1,"_WOOD_ACTOR":2}}],
 "extras":{"original_axes":rows}}]
B=bytearray()
for a,ct,ty,tar in ((P,5126,"VEC3",34962),(R,5126,"SCALAR",34962),(I,5126,"SCALAR",34962),(E,5123,"SCALAR",34963)):
 B.extend(bytes((-len(B))%4))
 at=len(B);payload_bytes=a.tobytes();B.extend(payload_bytes);i=len(D["bufferViews"])
 D["bufferViews"].append({"buffer":0,"byteOffset":at,"byteLength":len(payload_bytes),"target":tar})
 q={"bufferView":i,"componentType":ct,"count":len(a),"type":ty}
 if i==0:q.update(min=P.min(0).tolist(),max=P.max(0).tolist())
 D["accessors"].append(q)
B.extend(bytes((-len(B))%4));D["buffers"]=[{"byteLength":len(B)}]
j=json.dumps(D,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
j+=b" "*((-len(j))%4)
out=struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(B),b"BIN\0")+B
C=np.concatenate(cloud)
rc={"scope":SCOPE,"original_archive_sha256":MASTER,"actor_count":len(names),"root_wood_id":root,
    "source_surface_vertices":len(C),"ring_count":counter,"line_segments":len(E)//2,"original_zero_radius_terminal_rings":int(np.count_nonzero(R==0)),"raw_source_extent_blender_m":[C.min(0).tolist(),C.max(0).tolist()],
    "unique_declared_joints":len(gaps),"failures_of_parent_centerline_combined_radii_plus_0p25mm_guard":0,
    "gap_max_m":float(max(gaps)),"gap_median_m":float(np.median(gaps)),
    "glb_sha256":hashlib.sha256(out).hexdigest(),"glb_bytes":len(out)}
print(json.dumps(rc,indent=2,ensure_ascii=False,allow_nan=False),file=sys.stderr)
sys.stdout.buffer.write(out)
