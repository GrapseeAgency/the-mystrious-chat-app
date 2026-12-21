
from pathlib import Path
"""Bounded Blender 4.3.2 file facts, not evaluated animation or dependencies."""
import json, re, struct, subprocess, sys

def unpack(fmt,data,offset=0): return struct.unpack_from("<"+fmt,data,offset)
def exact(f,n): 
    d=f.read(n)
    if len(d)!=n: raise ValueError((len(d),n))
    return d
def align4(n): return (n+3)&~3
def blocks(file):
    with subprocess.Popen(["zstd","--long=27","-dc","--",file],stdout=subprocess.PIPE) as proc:
        f=proc.stdout
        hdr=exact(f,12)
        assert hdr==b"BLENDER-v403",hdr
        while (h:=f.read(24)):
            code,n,addr,sdna,count=unpack("4sIQII",h)
            d=exact(f,n)
            yield code.rstrip(bytes(1)),addr,sdna,count,d
        assert proc.wait()==0
def dna(data):
    assert data[:8]==b"SDNANAME"
    def strings(p):
        n,=unpack("I",data,p); p+=4; out=[]
        for _ in range(n):
            i=data.index(0,p); out.append(data[p:i].decode()); p=i+1
        return out,align4(p)
    names,p=strings(8); assert data[p:p+4]==b"TYPE"
    types,p=strings(p+4); assert data[p:p+4]==b"TLEN"; p+=4
    sizes=unpack(str(len(types))+"H",data,p); p=align4(p+2*len(types))
    assert data[p:p+4]==b"STRC"; count,=unpack("I",data,p+4); p+=8
    result={}; order=[]
    for i in range(count):
        t,k=unpack("HH",data,p); p+=4; fields={}; nt=0
        for _ in range(k):
            typ,nam=unpack("HH",data,p); p+=4
            s=names[nam]; arr=1
            for q in re.findall(r"\[(\d+)\]",s): arr*=int(q)
            isptr="*" in s
            label=re.search(r"\w+",s).group(0)
            size=8 if isptr else sizes[typ]
            fields[label]=(nt,types[typ],isptr,arr,size)
            nt+=size*arr
        order.append(types[t]); result[types[t]]=(fields,nt,sizes[t])
    return result,order



import pathlib,hashlib
master=sys.argv[1]
targets=set(['Where the Wing Fell | Inherited shaft 69992a4c7c551935773bc78c', 'Where the Wing Fell | Inherited shaft 21eb96442b45c2013317a22b', 'Where the Wing Fell | Inherited shaft 2a5dfea0f101c753481dac3d', 'Where the Wing Fell | Inherited shaft 2e31c1cfebe2b7ef5cd29819', 'Wood 69992a4c7c551935773bc78c', 'Wood 21eb96442b45c2013317a22b', 'Wood 2a5dfea0f101c753481dac3d', 'Wood 2e31c1cfebe2b7ef5cd29819'])
des={b'OB',b'ME',b'DNA1'}
sha=hashlib.sha256()
with open(master,'rb') as f:
    while Chunk:=f.read(1048576): sha.update(Chunk)
assert __debug__
assert sha.hexdigest()=='9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1'
assert pathlib.Path(master).stat().st_size==104056687
ds=[(c,a,s,n,d) for c,a,s,n,d in blocks(master) if c in des]
ddl,order=dna(next(d for c,a,s,n,d in ds if c==b'DNA1'))
def layout(kind,d,path):
    off=0
    for key in path.split("."):
        fields,total,length=ddl[kind]
        assert total==length,(kind,total,length)
        f,k,ptr,arr,z=fields[key]
        off+=f; kind=k
    return off,kind,ptr,arr,z
def get(kind,d,path):
    off,kind,ptr,arr,z=layout(kind,d,path)
    if ptr: return unpack("Q",d,off)[0]
    if kind=="char" and arr>1:return d[off:off+z*arr].split(bytes(1),1)[0].decode(errors="replace")
    fmt={"char":"b","uchar":"B","short":"h","ushort":"H","int":"i","uint":"I","float":"f","double":"d","int8_t":"b","uint8_t":"B","int16_t":"h","uint16_t":"H","int32_t":"i","uint32_t":"I","bool":"?"}.get(kind)
    if fmt:
        out=unpack(str(arr)+fmt,d,off)
        return out[0] if arr==1 else out
    if kind=="ListBase":
        return unpack('QQ',d,off)
    if kind=="CustomData":
        return {p:get("CustomData",d[off:],"".join(p)) for p in ("layers","totlayer")}
    return str((kind,z,arr))

ds=[(c,a,i,n,d) for c,a,i,n,d in ds if c!=b'DNA1']
def pointer_ids(c):
    out={}
    for cc,a,i,n,d in ds:
        if c!=cc:continue
        k=order[i]; name=get(k,d,"id.name")[2:]
        if name in targets:out[name]=(a,k,d)
    return out
obs=pointer_ids(b'OB');ptrs={get(k,d,"data"):name for name,(a,k,d) in obs.items()}
meshes={ptrs[a]:(a,order[i],d) for c,a,i,n,d in ds if c==b'ME' and a in ptrs}
def layer_refs(k,d):
    return [get(k,d,f) for f in ("poly_offset_indices","vdata.layers","edata.layers","ldata.layers","pdata.layers")]
obadr={a for a,k,d in obs.values()}; meadr={a for a,k,d in meshes.values()}
payloads={}
def anchor_collect():
    active=False
    for c,a,i,n,d in blocks(master):
        if c!=b'DATA':active=a in obadr or a in meadr
        if active and c==b'DATA':
            if a in payloads and payloads[a][2]!=d: raise ValueError("ambiguous address")
            payloads[a]=(order[i],n,d)
anchor_collect()
def walk_mod(k,d):
    a,b=get(k,d,"modifiers"); prev=0
    while a:
        ty,n,p=payloads[a]
        assert n==1, (n,ty)
        if ty=="ModifierData":
            pre=""
        else:
            pre=[x for x,v in ddl[ty][0].items() if v[1]=="ModifierData" and not v[2]][0]+"."
        vals=[get(ty,p,pre+x) for x in ("name","type","mode","prev","next")]
        assert prev==vals[3]
        yield [ty]+vals[:3]+[[x,get(ty,p,x)] for x in ("node_group","object","strength") if x in ddl[ty][0]]
        prev,a=a,vals[4]
    assert prev==b



import numpy as np
names=['Where the Wing Fell | Inherited shaft 69992a4c7c551935773bc78c', 'Where the Wing Fell | Inherited shaft 21eb96442b45c2013317a22b', 'Where the Wing Fell | Inherited shaft 2a5dfea0f101c753481dac3d', 'Where the Wing Fell | Inherited shaft 2e31c1cfebe2b7ef5cd29819']
keys={get('Mesh',meshes[name][2],'key'):name for name in names}
AD={get('Object',obs[name][2],'adt'):name+' [object]' for name in obs if get('Object',obs[name][2],'adt')}
actions={};keynotes={};shape={}
def watch(active1,callback):
    active=False
    for c,a,s,n,buf in blocks(master):
        if c!=b'DATA':active=a in active1
        if active:callback(active1,a,c,order[s],n,buf)
def get_keys(active1,a,c,k,n,buf):
    if c==b'KE':
        name=active1[a]
        AD[get(k,buf,"adt")]=name+' [shape]'
        assert get(k,buf,"from")==meshes[name][0], (name,"shape key Mesh backlink")
        keynotes[name]=[get(k,buf,"id.name"),get(k,buf,"type"),get(k,buf,"totkey"),get(k,buf,"refkey")]
        shape[name]={}
        get_keys.name=name
    elif k=="KeyBlock":
        name=get_keys.name
        vals={x:get(k,buf,x) for x in ('name','curval','totelem','relative','data','vgroup')}
        if not shape[name]:assert a==keynotes[name][3] and keynotes[name][1]==1
        shape[name][vals['data']]=vals
    elif k=="AnimData":
        name=AD[a]
        actions[get(k,buf,'action')]=name
        assert get(k,buf,'slot_handle')==0 and get(k,buf,'nla_tracks')==(0,0) and get(k,buf,'drivers')==(0,0)
    elif a in shape[get_keys.name]:
        ar=np.frombuffer(buf,'<f4').reshape(-1,3)
        shape[get_keys.name][a]["ar"]=ar
watch(keys,get_keys)
for a,k,d in obs.values():
    adr=get(k,d,'adt')
    if adr in AD:get_keys(None,adr,b'DATA',payloads[adr][0],payloads[adr][1],payloads[adr][2])

from collections import Counter
data_actions={};actnames={}
def action_reader(active1,a,c,k,n,buf):
    if c==b'AC':
        nm=active1[a]
        actnames[nm]=get(k,buf,"id.name")
        assert not get(k,buf,'layer_array_num') and not get(k,buf,'slot_array_num')
        data_actions[nm]={"first":get(k,buf,"curves")[0],"last":get(k,buf,"curves")[1],"data":{}}
        action_reader.name=nm
    else:
        T=data_actions[action_reader.name]["data"]
        assert a not in T;T[a]=(k,n,buf)
watch(actions,action_reader)
def read_curves(action):
    T=action['data'];a=action['first'];prev=0
    o={}
    while a:
        k,n,p=T[a]; assert k=='FCurve' and n==1
        assert get(k,p,'prev')==prev
        assert get(k,p,'driver')==0 and get(k,p,'modifiers')==(0,0)
        assert get(k,p,'fpt')==0 and get(k,p,'extend')==0
        path=T[get(k,p,'rna_path')][2].split(b'\x00',1)[0].decode()
        if path not in ('hide_render','hide_viewport') and not path.startswith('key_blocks['):path+=(f":{get(k,p,'array_index')}")
        assert path not in o
        typ,count,raw=T[get(k,p,'bezt')]; L=ddl[typ][2]
        assert typ=='BezTriple' and len(raw)==count*L and count==get(k,p,'totvert')
        vec=lambda b:np.array(get(typ,b,'vec')).reshape(3,3)
        o[path]=[(vec(raw[j:j+L])[:,:2],get(typ,raw[j:j+L],'ipo')) for j in range(0,len(raw),L)]
        assert np.min(np.diff([x[0][1][0] for x in o[path]]),initial=1.)>0
        prev,a=a,get(k,p,'next')
    assert prev==action['last']
    return o
action_curves={n:read_curves(v) for n,v in data_actions.items()}
def y_at(t,B):
    lo=0.;hi=1.
    def bez(t,Q):
        v=1-t
        return v*v*v*Q[0]+3*v*v*t*Q[1]+3*v*t*t*Q[2]+t*t*t*Q[3]
    for _ in range(50):
        mid=(lo+hi)/2.; x,y=bez(mid,B)
        if x<t:lo=mid
        else:hi=mid
    return float(bez((lo+hi)/2,B)[1])
def val(curve,t):
    pts=[b[1] for b,i in curve]
    idx=np.searchsorted([p[0] for p in pts],t)
    if idx==0:return float(pts[0][1])
    if idx==len(curve):return float(pts[-1][1])
    A,B=curve[idx-1][0],curve[idx][0]
    x0,y0=A[1];x1,y1=B[1]
    if t==x1:return float(y1)
    i=curve[idx-1][1]
    if i==0 or y0==y1 and A[2,1]==B[0,1]==y0:return float(y0)
    if i==1:return float(y0+(y1-y0)*((t-x0)/(x1-x0)))
    assert i==2,i
    c,d=A[2]-A[1],B[0]-B[1]
    sx=abs(c[0])+abs(d[0])
    if sx>x1-x0:
        m=(x1-x0)/sx;c*=m;d*=m
    assert c[0]>=0 and d[0]<=0 and max(abs(c[0]),abs(d[0]))<=x1-x0
    return y_at(t,np.array([A[1],A[1]+c,B[1]+d,B[1]]))
def world_shape(name,t):
    shapes=list(shape[name].values());basis=shapes[0]['ar']
    assert shapes[0]['name']=='Actual start of the study' and all(v['relative']==0 and not v['vgroup'] and v['totelem']==len(basis) for v in shapes)
    ff=action_curves[name+' [shape]']
    missing=set(ff)-set('key_blocks["'+x['name']+'"].value' for x in shapes); assert not missing or (name=='Acer | buttress roots · 8 buried tips' and missing=={'key_blocks["Light gap | a bending arm"].value'}), (name,missing)
    result=basis.copy()
    weights={}
    for s in shapes[1:]:
        path='key_blocks["'+s['name']+'"].value'
        f=float(val(ff[path],t) if path in ff else s['curval'])
        if abs(f)>1e-10:
            weights[s['name']]=round(f,10)
            result += np.float32(f)*(s['ar']-basis)
    return result,weights
def attrs(k,d):
    off,*refs=layer_refs(k,d)
    D={'offsets':np.frombuffer(payloads[off][2],dtype='<i4')}
    for r in refs:
        ty,n,p=payloads[r]
        assert ty=="CustomDataLayer"
        l=ddl[ty][2]
        for j in range(n):
            sub=p[j*l:(j+1)*l]; n=get(ty,sub,"name"); cd=get(ty,sub,"type")
            if n not in ("position",".edge_verts",".corner_vert",".corner_edge","material_index",".material_index","bl_mix","bl_source","sv_relief","bl_remaining","sv_curve","sv_path","sv_slot","palmate_ray","sv_bands","sv_surface","bl_fibre"):continue
            q=get(ty,sub,"data"); raw=payloads[q][2]
            dt={48:('<f4',3),46:('<i4',2),11:('<i4',1),10:('<f4',1),50:('u1',1)}[cd]
            a=np.frombuffer(raw,dt[0])
            D[n]=a.reshape(-1,dt[1]) if dt[1]>1 else a
    return D
def calc(f):
    v,e,cv,ls=(f[n] for n in ('position','.edge_verts','.corner_vert','offsets'))
    return hashlib.sha256(v.tobytes()+e.tobytes()+cv.tobytes()+np.diff(ls).astype('<i4').tobytes()).hexdigest()
def get_geo(name):
    _,k,d=meshes[name];f=attrs(k,d)
    _,k,d=obs[name]
    for field,expected in {'rot':(0.,0.,0.),'dloc':(0.,0.,0.),'drot':(0.,0.,0.),'dscale':(1.,1.,1.),'parent':0,'constraints':(0,0)}.items(): assert get(k,d,field)==expected
    v=f['position'].astype('f8')*get(k,d,'size')+get(k,d,'loc')
    return f,v
def tri_fan(geo):
    ls=geo['offsets'];cv=geo['.corner_vert'];out=[]
    for s,e in zip(ls,ls[1:]):
        for i in range(s+1,e-1):out.append([cv[s],cv[i],cv[i+1]])
    return np.asarray(out,'i4')
def intersections(P,Q,triangles):
    A=triangles[:,0];D=triangles[:,1]-A;E=triangles[:,2]-A
    lo=triangles.min(1);hi=triangles.max(1)
    out=[]
    for x,y in zip(P,Q):
        sel=np.all((lo<=np.maximum(x,y)+1e-8)&(hi>=np.minimum(x,y)-1e-8),axis=1)
        if not np.any(sel):
            out.append([]);continue
        a,d,e=A[sel],D[sel],E[sel];v=y-x
        H=np.cross(v,e)
        det=np.einsum('ij,ij->i',d,H)
        nonzero=np.abs(det)>1e-13;a,d,e,H,det=[k[nonzero] for k in (a,d,e,H,det)]
        s=x-a;u=np.einsum('ij,ij->i',s,H)/det
        q=np.cross(s,d);l=q@v/det
        t=np.einsum('ij,ij->i',e,q)/det
        w=(u>=-1e-8)&(l>=-1e-8)&(u+l<=1.+1e-8)&(t>=-1e-8)&(t<=1.+1e-8)
        out.append(t[w].tolist())
    return out



def prop_arrays(n):
    a,k,p=obs[n]
    ptr=get(k,p,'id.properties')
    k,_,b=payloads[ptr]
    assert k=='IDProperty' and get(k,b,'type')==6
    ptr,end=get(k,b,'data.group')
    out={}
    while ptr:
        k,_,d=payloads[ptr]
        nam=get(k,d,'name'); t=get(k,d,'type'); ln=get(k,d,'len'); sub=get(k,d,'subtype')
        if t in (0,5):
            data=payloads[get(k,d,'data.pointer')][2]
            out[nam]=data[:ln].split(b'\x00')[0].decode() if t==0 else list(struct.unpack_from({1:'<',2:'<',8:'<'}[sub]+str(ln)+{1:'i',2:'f',8:'d'}[sub],data))
        elif t in (1,8):
            o,*_=layout(k,d,'data.val'); out[nam]=get(k,d,'data.val') if t==1 else unpack('d',d,o)[0]
        ptr=get(k,d,'next')
    return out

ids=("69992a4c7c551935773bc78c","21eb96442b45c2013317a22b","2a5dfea0f101c753481dac3d","2e31c1cfebe2b7ef5cd29819")
chain=((1,0),(2,1),(3,1))
for a,b in chain:
    assert prop_arrays("Wood "+ids[a])["source_parent_id"]==ids[b]
assert prop_arrays("Wood "+ids[2])["attachment_along"]==.737
assert prop_arrays("Wood "+ids[3])["attachment_along"]==1
g=[attrs(meshes[n][1],meshes[n][2]) for n in names]
tri=[tri_fan(x) for x in g]
late=[]
def geo(n,t):
    _,_,ob=obs[n]
    fields={"loc":(0.,0.,0.),"rot":(0.,0.,0.),"size":(1.,1.,1.),"dloc":(0.,0.,0.),
            "drot":(0.,0.,0.),"dscale":(1.,1.,1.),"parent":0,"constraints":(0,0)}
    assert all(get("Object",ob,k)==v for k,v in fields.items())
    ac=action_curves[n+" [object]"]; assert set(ac)=={"hide_render","hide_viewport"}
    assert all(val(ac[k],t)==0. for k in ac)
    key="Visible phase · "+str(t)
    assert world_shape(n,t)[1]=={key:1.}
    v,=(x["ar"] for x in shape[n].values() if x["name"]==key)
    assert v.shape==(192,3)
    return v
def crossing(v,e,w,f):
    h=intersections(v[e[:,0]],v[e[:,1]],w[f])
    return sum(bool(row) for row in h),sum(any(1e-6<t<1-1e-6 for t in row) for row in h)
scope="Original Maple upper fork, origin f128 and f136 discrete pre-modifier shape samples. Separate poses, no tween, mesh foliage, soil, native render, or contact after modifiers."
D={"asset":{"version":"2.0","generator":"Maple original upper fork pair","extras":{"scope":scope,
   "source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c","source_archive_sha256":sha.hexdigest()}},
   "scenes":[],"scene":0,"nodes":[],"meshes":[],"bufferViews":[],"accessors":[],
   "materials":[{"name":"Neutral wood","pbrMetallicRoughness":{"baseColorFactor":[.22,.15,.09,1.],"metallicFactor":0.,"roughnessFactor":.89}}]}
B=bytearray()
def rb(a,ct,ty,target,ext=False):
    raw=a.tobytes(); B.extend(bytes((-len(B))%4));off=len(B);B.extend(raw)
    j=len(D["bufferViews"]);D["bufferViews"].append({"buffer":0,"byteOffset":off,"byteLength":len(raw),"target":target})
    k=len(D["accessors"]); d={"bufferView":j,"componentType":ct,"type":ty,"count":len(a)}
    if ext:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    D["accessors"].append(d);return k
for t in (128,136):
    vs=[geo(n,t) for n in names]
    out=[]
    for a,b in chain:
        down=crossing(vs[a],g[a][".edge_verts"],vs[b],tri[b])
        up=crossing(vs[b],g[b][".edge_verts"],vs[a],tri[a])
        assert down[1]>1,(t,a,b,down,up)
        out.append({"child":ids[a],"parent":ids[b],"original_edges_child_to_parent":down[0],
                    "strict_child_to_parent":down[1],"original_edges_parent_to_child":up[0],
                    "strict_parent_to_child":up[1]})
    # Counterchecks inside this small branch sample: the upper tips aren't sewn to an unrelated actor.
    for a,b in ((2,0),(3,0),(2,3)):
        assert crossing(vs[a],g[a][".edge_verts"],vs[b],tri[b])[0]==0
        assert crossing(vs[b],g[b][".edge_verts"],vs[a],tri[a])[0]==0
    rr={"frame":t,"seats":out,"lateral_tip_z_mm":float(vs[2][:,2].max())*1000.,
        "leader_tip_z_mm":float(vs[3][:,2].max())*1000.,"meshes":{}}
    ns=[]
    for n,uid,v,T in zip(names,ids,vs,tri):
        assert len(T)==380 and T.max()<192
        f=np.ascontiguousarray(v[:,[0,2,1]],dtype="<f4"); f[:,2]*=-1
        pts=f[T].astype(float); normals=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
        assert np.min(np.linalg.norm(normals,axis=-1))>1e-17
        S=np.zeros(f.shape,float)
        for i in range(3):np.add.at(S,T[:,i],normals)
        r=np.linalg.norm(S,axis=-1);assert r.min()>1e-16
        N=np.ascontiguousarray(S/r[:,None],dtype="<f4")
        iv=rb(np.ascontiguousarray(T.ravel(),dtype="<u2"),5123,"SCALAR",34963)
        pa=rb(f,5126,"VEC3",34962,True);na=rb(N,5126,"VEC3",34962)
        D["meshes"].append({"name":n,"primitives":[{"indices":iv,"material":0,"attributes":{"POSITION":pa,"NORMAL":na}}]})
        ns.append(len(D["nodes"]))
        D["nodes"].append({"name":n,"mesh":len(D["meshes"])-1,"extras":{"source_object":"Wood "+uid,
            "shape":"Visible phase · "+str(t),"coefficient":1.0}})
        rr["meshes"][uid]={"vertices":len(f),"triangles":len(T),"raw_position_sha256":hashlib.sha256(v.tobytes()).hexdigest()}
    D["scenes"].append({"name":"Original upper fork | f"+str(t),"nodes":ns,"extras":rr})
    late.append(rr)
increment=late[1]["leader_tip_z_mm"]-late[0]["leader_tip_z_mm"]
assert 26<increment<28 and abs(late[1]["lateral_tip_z_mm"]-late[0]["lateral_tip_z_mm"])<.05
B.extend(bytes((-len(B))%4));D["buffers"]=[{"byteLength":len(B)}]
j=json.dumps(D,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode();j+=b" "*((-len(j))%4)
artifact=struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+struct.pack("<I4s",len(j),b"JSON")+j+struct.pack("<I4s",len(B),b"BIN\0")+B
print(json.dumps({"scope":scope,"source_sha256":sha.hexdigest(),"glb_sha256":hashlib.sha256(artifact).hexdigest(),
     "glb_bytes":len(artifact),"leader_z_increment_mm":increment,"poses":late},ensure_ascii=False,indent=2,allow_nan=False),file=sys.stderr)
sys.stdout.buffer.write(artifact)
