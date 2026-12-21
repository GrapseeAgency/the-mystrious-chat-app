from pathlib import Path
import hashlib, json, sys
assert __debug__ and len(sys.argv)==4
reader, scaffold, master=sys.argv[1:]
raw=Path(scaffold).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="a4e55a15297b07de926bd61e636d947a1a27378c49b16935b0f185d614eb7ed8"
sys.argv=[sys.argv[0],reader,master]
s=raw.decode("utf-8")
s=s.replace('"attachment_along","kind")','"attachment_along","kind","spring_frame","tip_frame","first_day_record","shoot_kind")')
exec(s.split('forest={}',1)[0])
r={}
for a in src:
 n,b=O[a];p=prop(b)
 if p['spring_frame']<=49:r[p['source_organ_id']]=(a,b,p)
keys={get("Mesh",meshes[get("Object",b,"data")],"key"):uid for uid,(a,b,p) in r.items()}
assert len(keys)==len(r)
ke={};KP={};a2uid={};kact={};kdata={};ka={};oe={}
for code,a,i,n,b in blocks(master):
 k=order[i]
 if code!=b'DATA':
  active=a in keys
  if active:
   uid=keys[a];ke[uid]=(a,b); KP[uid]=[];kdata[uid]={}; ad=get(k,b,'adt')
   assert get(k,b,"type")==1 and get(k,b,"from")==get("Object",r[uid][1],"data")
   assert ad and ad not in a2uid
   a2uid[ad]=uid
 elif active:
  if k=='KeyBlock':
   assert not get(k,b,"vgroup") and not (get(k,b,"flag")&1)
   KP[uid].append((a,get(k,b,'name'),get(k,b,'curval'),get(k,b,'data'),get(k,b,'relative'),get(k,b,'totelem')))
  elif a in a2uid:
   assert k=="AnimData" and get(k,b,"slot_handle")==0 and get(k,b,"nla_tracks")==get(k,b,"drivers")== (0,0)
   action=get(k,b,'action')
   assert action and action not in kact
   kact[action]=("shape",uid)
  kdata[uid][a]=b
assert len(keys)==len(kact)==55
for uid,(oid,ob,p) in r.items():
 addr=get("Object",ob,"adt")
 if addr:
  k,n,b=payload[addr]
  assert k=="AnimData" and get(k,b,"slot_handle")==0 and get(k,b,"nla_tracks")==get(k,b,"drivers")== (0,0)
  action=get(k,b,"action")
  assert action and action not in kact
  kact[action]=("object",uid)
A={}
for code,a,i,n,b in blocks(master):
 k=order[i]
 if code!=b'DATA':
  active=a in kact
  if active:
   ident=kact[a];A[ident]=(b,{})
 elif active:A[ident][1][a]=(k,n,b)
def curves(kind,uid):
 h,T=A[kind,uid]
 assert not get("bAction",h,"flag")&(1<<9) and not get("bAction",h,"layer_array_num") and not get("bAction",h,"slot_array_num")
 info=[]
 a,last=get('bAction',h,'curves'); prev=0
 while a:
  k,n,p=T[a];assert k=='FCurve' and n==1 and get(k,p,"prev")==prev
  assert not get(k,p,"driver") and not get(k,p,"fpt") and get(k,p,"modifiers")== (0,0) and get(k,p,"extend")==0
  assert not get(k,p,"flag")&((1<<4)|(1<<10))
  gp=get(k,p,"grp")
  if gp:
   gk,gn,gp0=T[gp]
   assert gk=="bActionGroup" and not get(gk,gp0,"flag")&(1<<4)
  path=T[get(k,p,'rna_path')][2].split(bytes(1),1)[0].decode()
  br=get(k,p,'bezt')
  assert br
  ty,count,raw=T[br];L=ddl[ty][2]
  vv=[(get(ty,raw[j:j+L],'vec')[3],get(ty,raw[j:j+L],'vec')[4],get(ty,raw[j:j+L],'ipo'),get(ty,raw[j:j+L],'vec')[1],get(ty,raw[j:j+L],'vec')[7]) for j in range(0,len(raw),L)]
  assert len(vv)==count==get(k,p,"totvert") and all(x[0]<y[0] for x,y in zip(vv,vv[1:]))
  info.append((path,vv))
  prev,a=a,get(k,p,'next')
 assert prev==last and len({x[0] for x in info})==len(info)
 return info
def calc_weight(track,t=49):
 xx=np.array([i[0] for i in track]);y=np.array([i[1] for i in track])
 q=int(np.searchsorted(xx,t))
 if q<len(xx) and xx[q]==t:return y[q],'knot'
 if not q:return y[0],'pre_const'
 if q==len(xx):return y[-1],'post_const'
 if track[q-1][2]!=1:
  if y[q-1]==y[q]==track[q-1][4]==track[q][3]:return y[q], 'flat_handles'
  if track[q-1][2]==0:return y[q-1], 'constant_segment'
  raise ValueError(('nonlinear',track[q-1],track[q]))
 v=y[q-1]+(y[q]-y[q-1])*(t-xx[q-1])/(xx[q]-xx[q-1])
 return v,'inside_equal' if y[q-1]==y[q] else 'inside_linear'
from collections import Counter
P={}; C=Counter(); CV=Counter()
for uid,(o,ob,p) in r.items():
 m=meshes[get("Object",ob,"data")]; ku=KP[uid]
 assert ku[0][1]=='Basis' and ku[0][0]==get("Key",ke[uid][1],"refkey")
 assert len(ku)==get("Key",ke[uid][1],"totkey") and all(k[4]==0 for k in ku)
 assert p["spring_frame"]<=p["tip_frame"]<49
 if ("object",uid) in A:
  assert {k for k,_ in curves("object",uid)} <= {"hide_render","hide_viewport"}
 oget=lambda n:get("Object",ob,n)
 assert oget("rotmode")==1 and oget("track")==0 and oget("quat")==oget("dquat")== (1.,0.,0.,0.)
 tracks=dict(curves("shape",uid))
 assert set(tracks)=={'key_blocks["'+j[1]+'"].value' for j in ku[1:]}
 c={path:calc_weight(t) for path,t in tracks.items()}
 assert c['key_blocks["First-year wood"].value'][1]=="knot"
 assert max(v for v,k in c.values())>0 and all(v==0 or k=="knot" or k=="post_const" for v,k in c.values())
 v=[np.frombuffer(kdata[uid][i[3]],'<f4').reshape(-1,3) for i in ku]
 assert v[0].tobytes()==layer(m,"vdata","position") and all(len(q)==ku[0][5]==len(v[0]) and np.isfinite(q).all() for q in v)
 f=v[0].copy(); E={}
 for i,j in enumerate(ku[1:],1):
  val,kind=c['key_blocks["'+j[1]+'"].value']; C[kind]+=1
  tr=tracks['key_blocks["'+j[1]+'"].value']
  tkidx=next((k0 for k0,p0 in enumerate(tr) if p0[0]==49),None)
  bound=[tr[tkidx][0],tr[tkidx][0]] if tkidx is not None else [tr[-1][0],tr[-1][0]] if kind=="post_const" else [tr[0][0],tr[0][0]] if kind=="pre_const" else [max(e[0] for e in tr if e[0]<49),min(e[0] for e in tr if e[0]>49)]
  E[j[1]]=[float(val),kind,bound];CV[(kind,val>0,j[4])]+=1
  f+=np.float32(val)*(v[i]-v[j[4]])
 tk=np.frombuffer(layer(m,'ldata','.corner_vert'),'<i4'); off=np.frombuffer(payload[get('Mesh',m,'poly_offset_indices')][2],'<i4')
 tri=[]
 for a,b in zip(off[:-1],off[1:]):
  q=tk[a:b]
  for k in range(1,len(q)-1):tri.append([q[0],q[k],q[k+1]])
 ed=np.frombuffer(layer(m,'edata','.edge_verts'),'<i4').reshape(-1,2)
 ce=np.frombuffer(layer(m,'ldata','.corner_edge'),'<i4')
 val=np.roll(tk,-1);val[off[1:]-1]=tk[off[:-1]]
 assert np.array_equal(np.diff(off)[:-2],np.full(len(off)-3,4)) and np.array_equal(np.diff(off)[-2:],(16,16))
 assert len(ce)==len(tk) and np.all((ce>=0)&(ce<len(ed)))
 assert np.array_equal(np.sort(ed[ce],1),np.sort(np.c_[tk,val],1))
 assert np.array_equal(np.bincount(ce,minlength=len(ed)),np.full(len(ed),2))
 loc=np.array(oget("loc"),"<f4")
 local=f
 f=f.astype(float)+loc;q=f.reshape(-1,16,3)
 center=q.mean(1); rad=np.linalg.norm(q-center[:,None,:],axis=-1).max(1)
 L=np.linalg.norm(np.diff(center,axis=0),axis=1).sum()
 assert len(v[0])%16==0 and L>.002
 assert max(rad)>0 and np.isfinite(f).all()
 P[uid]=(f,np.array(tri),ed,center,rad,L,p,E,local,loc)
def crossings(f,e,v,tr):
 mn=f[e].min(1); mx=f[e].max(1)
 u=v[tr]; a=u[:,0]; d=u[:,1]-a; b=u[:,2]-a
 tm=u.min(1); tx=u.max(1);out=0
 for j,edge in enumerate(e):
  idx=np.flatnonzero((np.maximum(mn[j],tm)<=np.minimum(mx[j],tx)+1e-12).all(1))
  if not len(idx):continue
  s=f[edge[1]]-f[edge[0]]
  h=np.cross(s,b[idx]); det=np.einsum('ij,ij->i',d[idx],h)
  kk=np.abs(det)>1e-16
  b0,b1,b2,h,det=a[idx][kk],d[idx][kk],b[idx][kk],h[kk],det[kk]
  t=f[edge[0]]-b0
  uu=np.einsum('ij,ij->i',t,h)/det
  q=np.cross(t,b1); vv=(q@s)/det
  ss=np.einsum('ij,ij->i',b2,q)/det
  out+=int(((uu>1e-8)&(vv>1e-8)&(uu+vv<1-1e-8)&(ss>1e-8)&(ss<1-1e-8)).sum())
 return out

def point_to_triangles(p, u):
    # Euclidean distance to the actual triangulated cap, including its edges.
    a,b,c = u.transpose(1,0,2)
    edges=np.stack((b-a,c-b,a-c),axis=1)
    starts=np.stack((a,b,c),axis=1)
    lengths=np.einsum("ijk,ijk->ij",edges,edges)
    t=np.clip(np.einsum("ijk,ijk->ij",p-starts,edges)/np.maximum(lengths,1e-30),0,1)
    d=np.linalg.norm(starts+t[:,:,None]*edges-p,axis=2).min()
    AB=b-a; AC=c-a; N=np.cross(AB,AC)
    nn=np.einsum("ij,ij->i",N,N)
    ok=nn>1e-28
    a,b,c,N,nn=a[ok],b[ok],c[ok],N[ok],nn[ok]
    s=np.einsum("ij,ij->i",p-a,N)/nn
    h=p-s[:,None]*N
    inside=np.ones(len(a),dtype=bool)
    for j,k in ((a,b),(b,c),(c,a)):
        inside &= np.einsum("ij,ij->i",np.cross(k-j,h-j),N)>=-1e-20
    if inside.any():d=min(d,float(np.abs(s[inside]*np.sqrt(nn[inside])).min()))
    return float(d)

assert C==Counter({"flat_handles":119,"post_const":79,"knot":55,"inside_equal":28,"pre_const":2})
root="1c73bbb2b483902c68e1709e"
assert [k for k,x in P.items() if not x[6]["source_parent_id"]]==[root]
joint={}
for uid,(v,tr,ed,center,rad,L,p,E,local,loc) in P.items():
    pid=p["source_parent_id"]
    check={uid}; k=pid
    while k:
        assert k in P and k not in check
        check.add(k);k=P[k][6]["source_parent_id"]
    assert root in check
    if not pid:continue
    pv,pt,pe,pc,pr,PL,pp,*_=P[pid]
    c=crossings(v,ed,pv,pt); q=crossings(pv,pe,v,tr)
    if c+q:
        joint[uid]={"strict_edge_triangle_crossings":[c,q]}
        continue
    assert p["attachment_along"]==1
    # No strict crossing at these original end-on joints: require endpoints to
    # meet both actual endcap surfaces, not just a centerline/radius envelope.
    c0=point_to_triangles(center[0],pv[pt[-14:]])
    p0=point_to_triangles(pc[-1],v[tr[-28:-14]])
    assert max(c0,p0)<2e-6 and np.linalg.norm(center[0]-pc[-1])<2e-6,(uid,c0,p0)
    joint[uid]={"endcap_center_surface_distance_m":[c0,p0]}
counts=Counter(tuple(x.keys())[0] for x in joint.values())
assert len(joint)==54 and counts==Counter({"strict_edge_triangle_crossings":52,"endcap_center_surface_distance_m":2})

def axis(x):
    q=np.array(x[..., [0,2,1]],"<f4",order="C",copy=True);q[...,2]*=np.float32(-1)
    return q
def inverse(x):
    q=np.array(x[..., [0,2,1]],"<f4",order="C",copy=True);q[...,1]*=np.float32(-1)
    return q
SCOPE=("Static original R11 juvenile core wood at authored main-study f49; shape keys and exact saved FCurve values only. "
       "No Breeze, GN, leaf/floor/bird geometry, rendered visibility, splicing, animation, or app. Not opening-scene f49.")
D={"asset":{"version":"2.0","generator":"Maple main f49 actual authored juvenile wood",
   "extras":{"scope":SCOPE,"source_archive_sha256":MASTER,"source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c",
             "original_scene":"Maple | Between the Lobes","original_clock_frame":49,"source_collection":"Source woody axes",
             "coordinate_contract":"Original local Blender (x,y,z) to glTF (x,z,-y), metres; exact source object translations kept separately.",
             "joint_contract":"Source-only strict edge/triangle crossings or endcap contact. Separate original meshes, not welded.",
             "coefficient_contract":"Per-actor [saved weight, sample authority, original key-frame bounds]. Relative key sums in float32, not evaluated native or invented interpolation."}},
   "scene":0,"scenes":[{"name":"Original Maple main f49 juvenile wood","nodes":[]}],
   "nodes":[],"meshes":[],"accessors":[],"bufferViews":[],
   "materials":[{"name":"Neutral original source wood","doubleSided":True,
      "pbrMetallicRoughness":{"baseColorFactor":[.34,.25,.17,1.],"metallicFactor":0,"roughnessFactor":.9}}]}
B=bytearray()
def store_acc(a,ty,kind,target):
    B.extend(bytes((-len(B))%4))
    at=len(B); B.extend(a.tobytes())
    vi=len(D["bufferViews"])
    D["bufferViews"].append({"buffer":0,"byteOffset":at,"byteLength":a.nbytes,"target":target})
    j=len(D["accessors"]);ow={"bufferView":vi,"count":len(a),"componentType":ty,"type":kind}
    if kind=="VEC3": ow.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    D["accessors"].append(ow)
    return j
wirepos=hashlib.sha256()
tris=0; zero=0
for idx,(uid,(v,tr,ed,center,rad,L,p,E,local,loc)) in enumerate(P.items()):
    eq=axis(local);assert inverse(eq).tobytes()==local.tobytes()
    ar=np.linalg.norm(np.cross(v[tr[:,1]]-v[tr[:,0]],v[tr[:,2]]-v[tr[:,0]]),axis=1)
    assert np.isfinite(ar).all() and (ar>0).any()
    zero+=int((ar==0).sum());tris+=len(tr)
    pos=store_acc(eq,5126,"VEC3",34962)
    assert tr.max()<65536
    ind=store_acc(np.asarray(tr.ravel(),"<u2"),5123,"SCALAR",34963)
    D["meshes"].append({"primitives":[{"attributes":{"POSITION":pos},"indices":ind,"material":0,"mode":4}]})
    meta={"source_organ_id":uid,"source_parent_id":p["source_parent_id"] or None,
          "source_shoot_kind":p["shoot_kind"],"attachment_along":p["attachment_along"],
          "authored_spring_tip":[p["spring_frame"],p["tip_frame"]],"source_key_weights":E,
          "pre_modifier_joint_to_original_parent":joint.get(uid)}
    D["nodes"].append({"name":"Wood "+uid,"mesh":idx,"translation":axis(loc).tolist(),"extras":meta})
    D["scenes"][0]["nodes"].append(idx)
    wirepos.update(local.tobytes()+loc.tobytes())
B.extend(bytes((-len(B))%4));D["buffers"]=[{"byteLength":len(B)}]
j=json.dumps(D,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
j+=b" "*((-len(j))%4)
out=(struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+struct.pack("<I4s",len(j),b"JSON")+
     j+struct.pack("<I4s",len(B),b"BIN\0")+B)
assert struct.unpack_from("<4sII",out)==(b"glTF",2,len(out))
sz,jtype=struct.unpack_from("<I4s",out,12);bl,btype=struct.unpack_from("<I4s",out,20+sz)
assert jtype==b"JSON" and btype==b"BIN\0" and len(out)==28+sz+bl
K=json.loads(out[20:20+sz]); binary=memoryview(out)[28+sz:]
def readacc(i,dtype):
    w=K["accessors"][i];view=K["bufferViews"][w["bufferView"]]
    return np.frombuffer(binary[view["byteOffset"]:view["byteOffset"]+view["byteLength"]],dtype)
for i,(uid,(_,tr,_,_,_,_,p,E,local,loc)) in enumerate(P.items()):
    node=K["nodes"][i];x=K["meshes"][node["mesh"]]["primitives"][0]
    assert node["extras"]["source_organ_id"]==uid and node["extras"]["source_key_weights"]==E
    assert node["extras"]["source_parent_id"]==(p["source_parent_id"] or None)
    assert inverse(np.array(node["translation"],"<f4")).tobytes()==loc.tobytes()
    assert inverse(readacc(x["attributes"]["POSITION"],"<f4").reshape(-1,3)).tobytes()==local.tobytes()
    assert readacc(x["indices"],"<u2").tobytes()==np.asarray(tr.ravel(),"<u2").tobytes()
V=np.concatenate([a[0] for a in P.values()])
receipt={"scope":SCOPE,"source_archive_sha256":MASTER,"authored_main_frame":49,
 "scope_selection":"All 55 original core wood actors with stored spring_frame <= 49; each tip_frame <49; root-closed graph",
 "actors":len(P),"continuing_study_ids":7,"other_original_juvenile_wood_actors":48,
 "source_shoot_kinds":Counter(x[6]["shoot_kind"] for x in P.values()),"vertices":len(V),"triangles":tris,"zero_area_triangles":zero,
 "weight_modes":C,"positive_post_knot_weights":sum(1 for x in P.values() for w,k,_ in x[7].values() if w>0 and k=="post_const"),
 "strict_bidirectional_joint_evidence_counts":counts,
 "end_on_joint_cap_distances_m":{u:x["endcap_center_surface_distance_m"] for u,x in joint.items() if "endcap_center_surface_distance_m" in x},
 "raw_world_bounds_blender_m":[V.min(0).tolist(),V.max(0).tolist()],
 "positions_translations_sha256":wirepos.hexdigest(),"packaged_triangles_and_positions_byte_roundtrip":True,
 "glb_bytes":len(out),"glb_sha256":hashlib.sha256(out).hexdigest(),"native_evaluated":False,"rendered":False}
print(json.dumps(receipt,indent=2,allow_nan=False,ensure_ascii=False),file=sys.stderr)
sys.stdout.buffer.write(out)
