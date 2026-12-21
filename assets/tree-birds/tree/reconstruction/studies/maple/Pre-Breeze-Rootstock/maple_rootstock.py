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


from pathlib import Path
assert __debug__, 'Run without -O; validation is mandatory.'
import pathlib,hashlib
master=sys.argv[1]
targets={'Wood 1c73bbb2b483902c68e1709e','Unbroken soil, distant woodland blur','F · From the first fork','Wood 7928c7472851f08047bb4eff','Wood a6e2bf1a36d1bb3b1a094056'}
des={b'OB',b'ME',b'DNA1'}
sha=hashlib.sha256()
with open(master,'rb') as f:
    while Chunk:=f.read(1048576): sha.update(Chunk)
assert sha.hexdigest()=="9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1"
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

targets|={'Acer | buttress roots · 8 buried tips','Cambium | fluted collar · occluded scars'}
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
names=[s for s in obs if s.startswith('Acer | buttress') or s.startswith('Cambium | fluted') or s=='Wood 1c73bbb2b483902c68e1709e']
keys={get('Mesh',meshes[name][2],'key'):name for name in names}
AD={get('Object',obs[name][2],'adt'):name+' [object]' for name in names if get('Object',obs[name][2],'adt')}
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
        keynotes[name]=[get(k,buf,"id.name"),get(k,buf,"type"),get(k,buf,"totkey")]
        shape[name]={}
        get_keys.name=name
    elif k=="KeyBlock":
        name=get_keys.name
        vals={x:get(k,buf,x) for x in ('name','curval','totelem','relative','data','vgroup')}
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
        assert path not in o and get(k,p,'array_index')==0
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
    assert shapes[0]['name']=='Basis' and all(v['relative']==0 and not v['vgroup'] and v['totelem']==len(basis) for v in shapes)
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
root='Wood 1c73bbb2b483902c68e1709e'; soil='Unbroken soil, distant woodland blur'
def attrs(k,d):
    off,*refs=layer_refs(k,d)
    D={'offsets':np.frombuffer(payloads[off][2],dtype='<i4')}
    for r in refs:
        ty,n,p=payloads[r]
        assert ty=="CustomDataLayer"
        l=ddl[ty][2]
        for j in range(n):
            sub=p[j*l:(j+1)*l]; n=get(ty,sub,"name"); cd=get(ty,sub,"type")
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
rf,rv=get_geo(root);sf,sv=get_geo(soil)
root_digest=calc(rf)
def tri_fan(geo):
    ls=geo['offsets'];cv=geo['.corner_vert'];out=[]
    for s,e in zip(ls,ls[1:]):
        for i in range(s+1,e-1):out.append([cv[s],cv[i],cv[i+1]])
    return np.asarray(out,'i4')
stri=tri_fan(sf)
def alt_tri(geo):
    ls=geo['offsets'];cv=geo['.corner_vert'];out=[]
    for s,e in zip(ls,ls[1:]):
        for i in range(s+2,e):out.append([cv[s+1],cv[i],cv[s if i==e-1 else i+1]])
    return np.asarray(out,'i4')
def z_hits(pts,ti):
    a,b,c=sv[ti].transpose(1,0,2)
    M=np.stack([b[:,:2]-a[:,:2],c[:,:2]-a[:,:2]],axis=-1)
    sel=np.abs(np.linalg.det(M))>1e-9
    a,b,c,M=a[sel],b[sel],c[sel],np.linalg.inv(M[sel])
    B=np.einsum('tij,ptj->pti',M,pts[:,None,:2]-a[None,:,:2])
    keep=np.min(np.concatenate([B,1.- B.sum(axis=2,keepdims=True)],axis=2),axis=2)>=-1e-9
    z=a[None,:,2]+B[:,:,0]*(b-a)[None,:,2]+B[:,:,1]*(c-a)[None,:,2]
    return [r[m] for r,m in zip(z,keep)]
def z_ab(pts):
    z1,z2=z_hits(pts,stri),z_hits(pts,alt_tri(sf))
    assert all(len(x)>0 for zz in (z1,z2) for x in zz)
    return np.array([list((min(x.min(),y.min()),max(x.max(),y.max()))) for x,y in zip(z1,z2)])
zh=z_ab(rv)

butt=next(n for n in names if '8 buried' in n)
coll=next(n for n in names if 'fluted collar' in n)
m={n:get_geo(n)[0] for n in (butt,coll,root,soil)}
def comps(verts,edges):
    P=list(range(len(verts)))
    def find(x):
        while P[x]!=x:
            P[x]=P[P[x]];x=P[x]
        return x
    for a,b in edges:P[find(int(a))]=find(int(b))
    return np.array([find(i) for i in range(len(P))])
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
phase={}
for t in (2897,3004):
    V={n:world_shape(n,t)[0] for n in m if n!=soil}
    VT=V[coll][tri_fan(m[coll])];VE=m[butt]['.edge_verts']
    W=V[butt]
    z=z_ab(W);assert np.all(z==z[0][0]) and abs(z[0,0]+.009)<1e-8
    act={'all_soil_hits_are_flat_z_m':z[0,0],'mesh_face_counts':{n:len(m[n]['offsets'])-1 for n in m}}
    C=comps(W,VE)
    lo,hi=W[VE[:,0]],W[VE[:,1]]
    plane_cross=np.flatnonzero((lo[:,2]<z[0,0])!=(hi[:,2]<z[0,0]))
    dt=(z[0,0]-lo[plane_cross,2])/(hi[plane_cross,2]-lo[plane_cross,2])
    loci=lo[plane_cross]+(hi[plane_cross]-lo[plane_cross])*dt[:,None]
    assert np.all(z_ab(loci)==z[0,0])
    crossed=intersections(lo,hi,VT)
    a1=m[root]['.edge_verts'];R=V[root]
    trunk_cross=intersections(R[a1[:,0]],R[a1[:,1]],VT)
    U=V[coll];a2=m[coll]['.edge_verts'];j0=U[a2[:,0]];j1=U[a2[:,1]]
    soil_cut=np.count_nonzero((j0[:,2]<z[0,0])!=(j1[:,2]<z[0,0]))
    report=[]
    for cid in sorted(set(C)):
        vi=C==cid;ed=C[VE[:,0]]==cid
        w=W[vi]; crossings=int(ed[plane_cross].sum())
        mark=[x for is_self,x in zip(ed,crossed) if is_self]
        missing=(not any(mark))
        rev=[]
        if missing:
            rb=W[tri_fan(m[butt])]; td=tri_fan(m[butt]); rb=rb[vi[td[:,0]]]
            selection=np.all((np.maximum(j0,j1)>=rb.min(axis=(0,1))-1e-7)&(np.minimum(j0,j1)<=rb.max(axis=(0,1))+1e-7),axis=1)
            rev=intersections(j0[selection],j1[selection],rb)
        report.append(dict(collar_edge_intersections_against_root_triangles_if_forward_missed=sum(bool(z) for z in rev),verts=len(w),z_min_max_mm=[float(w[:,2].min()*1000),float(w[:,2].max()*1000)],soil_intersecting_original_edges=crossings,distinct_original_root_edges_with_collar_triangle_intersections=int(sum(bool(ts) for ts in mark))))
    act.update(roots=report,collar_edges_crossing_soil_height=int(soil_cut),wood_edges_intersecting_collar=int(sum(bool(a) for a in trunk_cross)))
    phase[t]=act

root_digest='64124ae11916219f3aacb1af88fca26088425d6bd2c7f520b78100b02ef074e7'
assert calc(m[root])==root_digest
assert all(len(a['roots'])==8 and sum(v['soil_intersecting_original_edges'] for v in a['roots'])==200 and a['collar_edges_crossing_soil_height']==82 for a in phase.values())
for nm in (butt,coll,root):
    ar=next(iter(shape[nm].values()))['ar']
    assert np.array_equal(ar,m[nm]['position']),nm
    assert np.all(np.isfinite(ar))
    assert get('Object',obs[nm][2],"size")== (1.,1.,1.)
    assert get('Object',obs[nm][2],"loc")== (0.,0.,0.)
for nm in (coll,root):
    original=action_curves[nm+" [object]"]
    assert set(original)=={"hide_render","hide_viewport"}
    assert all(val(cf,t)==0. for cf in original.values() for t in phase)
_,k,soilob=obs[soil]
assert all(get(k,soilob,f)==expect for f,expect in (("adt",0),("modifiers",(0,0)),("parent",0),("constraints",(0,0))))
soil_tri=tri_fan(m[soil])
q=sv[soil_tri]
gg=(np.abs(q[:,:,2]+.009)<1e-8).all(1)
bb=.75
ii=np.all(q.min(1)[:,:2]<=bb,axis=1)&np.all(q.max(1)[:,:2]>=-bb,axis=1)
selected_soil_tri=soil_tri[gg & ii]
def patch_contains(Q):
    a,b,c=sv[selected_soil_tri].transpose(1,0,2)
    M=np.stack([b[:,:2]-a[:,:2],c[:,:2]-a[:,:2]],axis=-1)
    assert np.min(abs(np.linalg.det(M)))>1e-9
    B=np.einsum('tij,ptj->pti',np.linalg.inv(M),Q[:,:2,None].swapaxes(1,2)-a[None,:,:2])
    good=np.min(np.concatenate([B,1.-B.sum(axis=2,keepdims=True)],axis=2),axis=2)>=-1e-7
    return np.any(good,axis=1)
for t in phase:
    B=world_shape(butt,t)[0]
    edge=m[butt]['.edge_verts']
    lo,hi=B[edge[:,0]],B[edge[:,1]]
    cross=(lo[:,2]<-.009)!=(hi[:,2]<-.009)
    a,b=lo[cross],hi[cross]
    pts=a+(b-a)*((-.009-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    assert patch_contains(pts).all()
source_digest={nm:calc(a) for nm,a in m.items()}
SCOPE="Partial adult rootstock only. Original serialized Blender 4.3.2 pre-Breeze shape poses and native soil subset; neutral interchange materials. No Blender evaluation, native procedural bark/occlusion/GN, wind, canopy, viewer/app or juvenile proof."
glTF={"asset":{"version":"2.0","generator":"Maple R11 serialized rootstock interchange","extras":{"scope":SCOPE,"source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c","source_archive_sha256":sha.hexdigest(),"source_coordinates":"metres, export X,Z,-Y","archive_mesh_hashes":source_digest}},"scene":0,"scenes":[],"nodes":[],"meshes":[],"materials":[{"name":"Neutral diagnostic wood","pbrMetallicRoughness":{"baseColorFactor":[.25,.169,.116,1.],"metallicFactor":0.,"roughnessFactor":.95}},{"name":"Neutral diagnostic soil","pbrMetallicRoughness":{"baseColorFactor":[.145,.105,.07,1.],"metallicFactor":0.,"roughnessFactor":1.},"doubleSided":True}],"accessors":[],"bufferViews":[]}
views=glTF["bufferViews"];accessors=glTF["accessors"];binary=bytearray();exact={}
def append_access(data,ct,typ,target,include_range=False):
    raw=data.tobytes(); pad=(-len(binary))%4
    binary.extend(bytes(pad));off=len(binary); binary.extend(raw)
    view=len(views);views.append(dict(buffer=0,byteOffset=off,byteLength=len(raw),target=target))
    ac=len(accessors);v=dict(bufferView=view,byteOffset=0,componentType=ct,count=len(data),type=typ)
    if include_range:v.update(min=data.min(axis=0).tolist(),max=data.max(axis=0).tolist())
    accessors.append(v);exact[ac]=hashlib.sha256(raw).hexdigest()
    return ac
mesh_id={};receipt_mesh={}
def insert(name,V,F):
    reliable=np.isfinite(V).all() and np.min(F)>=0 and np.max(F)<len(V) and len(V)<65536
    assert reliable
    used,inverse=np.unique(F,return_inverse=True)
    vertices=np.ascontiguousarray(V[used][:,[0,2,1]],dtype='<f4');vertices[:,2]*=-1
    tris=np.ascontiguousarray(inverse.reshape(F.shape),dtype='<u2')
    UV=vertices[tris].astype(np.float64);faces=np.cross(UV[:,1]-UV[:,0],UV[:,2]-UV[:,0])
    D=np.linalg.norm(faces,axis=1)
    assert (D>1e-13).all(),(name,int(np.count_nonzero(D<=1e-13)))
    norm=np.zeros(vertices.shape,dtype=np.float64)
    for i in range(3):np.add.at(norm,tris[:,i],faces)
    d=np.linalg.norm(norm,axis=1);assert (d>1e-13).all(),name
    N=np.ascontiguousarray(norm/d[:,None],dtype='<f4')
    hashes=tuple(hashlib.sha256(a.tobytes()).hexdigest() for a in (vertices,tris,N))
    if hashes in mesh_id:return mesh_id[hashes]
    n=len(glTF['meshes']);mesh_id[hashes]=n
    pos=append_access(vertices,5126,"VEC3",34962,True)
    nor=append_access(N,5126,"VEC3",34962)
    ind=append_access(tris.ravel(),5123,"SCALAR",34963)
    glTF['meshes'].append(dict(name=name,extras={"source_object":name,"triangle_diagonal":"first-corner fan","first_last_source_vertex_indices":[int(used[0]),int(used[-1])]},primitives=[dict(attributes=dict(POSITION=pos,NORMAL=nor),indices=ind,material=int(name==soil),mode=4)]))
    receipt_mesh[str(n)]=dict(source_object=name,vertices=len(vertices),triangles=len(tris),sha256_position_indices_normal=hashes)
    back=vertices[:,[0,2,1]].copy();back[:,1]*=-1
    assert np.array_equal(back,V[used].astype('<f4'))
    return n
for phase_name,t in (('Summer source rootstock',2897),('Winter source rootstock',3004)):
    ids=[]
    for name in (root,coll,butt,soil):
        V,S=(sv,selected_soil_tri) if name==soil else (world_shape(name,t)[0],tri_fan(m[name]))
        j=insert(name,V,S)
        ids.append(len(glTF['nodes']))
        glTF['nodes'].append({"name":name,"mesh":j,"extras":{"authored_source_frame":t}})
    glTF['scenes'].append({"name":phase_name,"nodes":ids,"extras":phase[t]})
binary.extend(bytes((-len(binary))%4));glTF['buffers']=[{"byteLength":len(binary)}]
G=json.dumps(glTF,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
G+=b' '*((-len(G))%4)
packet=struct.pack('<4sII',b'glTF',2,28+len(G)+len(binary))+struct.pack('<I4s',len(G),b'JSON')+G+struct.pack('<I4s',len(binary),b'BIN\x00')+bytes(binary)
for ac,h in exact.items():
    v=views[accessors[ac]['bufferView']]
    off=v['byteOffset'];raw=packet[28+len(G)+off:28+len(G)+off+v['byteLength']]
    assert hashlib.sha256(raw).hexdigest()==h
print(json.dumps(dict(scope=SCOPE,input_archive_sha256=sha.hexdigest(),source_mesh_sha256=source_digest,phases=phase,unique_meshes=receipt_mesh,accessor_sha256=exact,glb_bytes=len(packet),glb_sha256=hashlib.sha256(packet).hexdigest()),separators=(',',':'),ensure_ascii=False),file=sys.stderr)
sys.stdout.buffer.write(packet)
