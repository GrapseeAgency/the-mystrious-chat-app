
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
targets=set(["Where the Wing Fell | Inherited shaft 1c73bbb2b483902c68e1709e","Where the Wing Fell | Inherited shaft 7928c7472851f08047bb4eff","Where the Wing Fell | Inherited shaft 69992a4c7c551935773bc78c","Where the Wing Fell | Inherited shaft a6e2bf1a36d1bb3b1a094056","Where the Wing Fell | Inherited shaft 21eb96442b45c2013317a22b","Where the Wing Fell | Inherited shaft 2a5dfea0f101c753481dac3d","Where the Wing Fell | Inherited shaft 2e31c1cfebe2b7ef5cd29819","Where the Wing Fell | True leaf 04","Where the Wing Fell | True leaf 05","Where the Wing Fell | True leaf 06"])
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
names=["Where the Wing Fell | Inherited shaft 1c73bbb2b483902c68e1709e","Where the Wing Fell | Inherited shaft 7928c7472851f08047bb4eff","Where the Wing Fell | Inherited shaft 69992a4c7c551935773bc78c","Where the Wing Fell | Inherited shaft a6e2bf1a36d1bb3b1a094056","Where the Wing Fell | Inherited shaft 21eb96442b45c2013317a22b","Where the Wing Fell | Inherited shaft 2a5dfea0f101c753481dac3d","Where the Wing Fell | Inherited shaft 2e31c1cfebe2b7ef5cd29819"]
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



t=160
leaf_names=["Where the Wing Fell | True leaf 04","Where the Wing Fell | True leaf 05","Where the Wing Fell | True leaf 06"]
stem_names=names
def get_lgeo(n):
    _,ki,d=meshes[n]
    return attrs(ki,d)
def verify_p(name):
    k="Object";_,_,ob=obs[name]
    for f,e in {'dloc':(0.,0.,0.),'drot':(0.,0.,0.),'dscale':(1.,1.,1.),'parent':0,'constraints':(0,0)}.items():
        assert get(k,ob,f)==e,(name,f)
    A=action_curves[name+' [object]']
    assert all(val(A[x],t)==0. for x in ('hide_render','hide_viewport'))
    if name in stem_names:
        assert (get(k,ob,'loc'),get(k,ob,'rot'),get(k,ob,'size'),set(A))==((0.,0.,0.),(0.,0.,0.),(1.,1.,1.),{'hide_render','hide_viewport'})
        assert world_shape(name,t)[1]=={'Visible phase · 160':1.}
        return next(v['ar'].astype(float) for v in shape[name].values() if v['name']=='Visible phase · 160')
    def f(n,d):return np.asarray([val(A[n+':'+str(a)],t) for a in range(d)],float)
    u=f("rotation_quaternion",4); w,x,y,z=u/np.linalg.norm(u)
    q=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    assert get(k,ob,'rotmode')==0
    P=get_lgeo(name)["position"].astype(float)
    M=np.eye(4); M[:3,:3]=q*f('scale',3);M[:3,3]=f('location',3); key_mats[name]=M
    return P@M[:3,:3].T+M[:3,3]
key_mats={}
V={n:verify_p(n) for n in (*stem_names,*leaf_names)}
G={n:get_lgeo(n) for n in V}
TRI={n:tri_fan(g) for n,g in G.items()}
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
def layers(n):
    _,k,b=meshes[n]; mptr=get(k,b,'mat');mat_count=get(k,b,'totcol')
    names=[get('CustomDataLayer',P[j*ddl['CustomDataLayer'][2]:],'name') for r in layer_refs(k,b)[1:] for _,n1,P in [payloads[r]] for j in range(n1)]
    m=payloads.get(mptr)

    return list(unpack(str(mat_count)+'Q',m[2])) if m else []

from collections import Counter
host=next(n for n in stem_names if '69992' in n)
trunk=next(n for n in stem_names if '7928' in n)
base=stem_names[0]
assert [n.split(' shaft ')[-1] for n in (base,trunk,host)]==['1c73bbb2b483902c68e1709e','7928c7472851f08047bb4eff','69992a4c7c551935773bc78c']
leaves=leaf_names[:2]
selected=[base,trunk,host,*leaves]
mseq={n:layers(n) for n in leaves}
mnames={}
for c,a,s,n,b in blocks(master):
    if a in {x for v in mseq.values() for x in v}:
        mnames[a]=get(order[s],b,'id.name')[2:]
assert len(mnames)==4 and mseq[leaves[0]]==mseq[leaves[1]]
def seat(A,B):
    aa,bb=V[A],V[B];EA,EB=G[A]['.edge_verts'],G[B]['.edge_verts']
    if np.any(np.minimum(aa.max(0),bb.max(0))<np.maximum(aa.min(0),bb.min(0))):
        return dict(organ=A,support=B,edges=[0,0],strict=[0,0]),[]
    H=intersections(aa[EA[:,0]],aa[EA[:,1]],bb[TRI[B]])
    Q=intersections(bb[EB[:,0]],bb[EB[:,1]],aa[TRI[A]])
    ah=[i for i,h in enumerate(H) if h]
    return dict(organ=A,support=B,edges=[len(ah),sum(bool(h) for h in Q)],strict=[sum(1 for h in obj for z in h if 1e-6<z<1-1e-6) for obj in (H,Q)]),ah
native_properties={}; contacts=[]; negatives=[]
for n,P,variant,expected in zip(leaves,([7,2147483647],[6,2147483647]),(18,2),([10,7],[8,6])):
    original=prop_arrays(n)
    assert original['parent_host']=='Acer | young leaf pairs · original node stations'
    assert original['instance_pid']==P and original['inherited_variant']==f'Leaf · seven lobes · {variant:02d}'
    M=np.array(original['source_world_matrix']).reshape(4,4)
    delta=float(np.max(np.abs(M-key_mats[n])))
    assert delta<1e-8 and np.array_equal(M[:,3],key_mats[n][:,3])
    assert val(action_curves[n+' [object]']['["new_leaf_native_opening_age"]:0'],t)==167.0
    mod=list(walk_mod(obs[n][1],obs[n][2]))
    assert len(mod)==1 and mod[0][4]==['node_group',139833441511200]
    archive_me=get('Mesh',meshes[n][2],'id.name')[2:]
    native_properties[n]=dict(original,source_mesh=archive_me,authored_f160_matrix=key_mats[n].tolist(),saved_opening_matrix_coefficient_max_delta=delta,replay_modifiers_not_launched=[mod[0][1]])
    for candidate in stem_names:
        c0,ef=seat(n,candidate)
        if candidate==host:
            assert c0['edges']==expected
            g=G[n]; ce=g['.corner_edge']; fi=g['offsets']; mi=g["material_index"]
            incident=[i for i,(a,b) in enumerate(zip(fi,fi[1:])) if any(int(j) in ef for j in ce[a:b])]
            roles=dict(Counter(mnames[mseq[n][int(mi[i])]] for i in incident))
            assert list(roles)==['Where the Wing Fell | Between the Lobes | Living petiole cuticl']
            contacts.append(dict(c0,petiole_material_only=roles,original_leaf_edge_ids=ef))
        else:
            assert c0['edges']==[0,0],c0
            negatives.append((n,candidate))
for A,B,d in ((host,trunk,[5,0]),(trunk,base,[9,0])):
    c0,ef=seat(A,B)
    assert c0['edges']==d
    contacts.append(c0)
for n in (base,trunk,host):
    op=prop_arrays(n)
    assert op['source_object']=='Wood '+n.split(' shaft ')[-1]
    native_properties[n]=dict(op,authored_shape_coefficient={"Visible phase · 160":1.0})
def tri_material(g):
    m=g['material_index']
    k=np.diff(g['offsets'])-2
    assert len(m)==len(k) and min(k)>0
    return np.repeat(m,k)
fields=('bl_mix','bl_source','sv_relief','bl_remaining','sv_curve','sv_path','sv_slot','palmate_ray','sv_bands','sv_surface','bl_fibre')
scope="Exact direct f160 authored Japanese maple source study: pair of opposite original petioles and original stem chain; neutral materials. No native render, modeled floor, motion, application integration, complete tree, or resolution of held f89 triangular leaf."
D={"asset":{"version":"2.0","generator":"Maple R11 original palmate source interchange","extras":{"scope":scope,"source_archive_sha256":sha.hexdigest(),"source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c","coordinate_contract":"X,Z,-Y in metres; original world mesh coordinates only"}},"scene":0,"scenes":[],"nodes":[],"meshes":[],"bufferViews":[],"accessors":[],"materials":[]}
def mtl(role,color,orig=None,double=False):
    d=dict(name=role,doubleSided=double,pbrMetallicRoughness=dict(baseColorFactor=[*color,1.],metallicFactor=0.,roughnessFactor=.89))
    if orig:d['extras']={'original_source_material_role':orig,'neutral_diagnostic_override':True}
    return d
D["materials"]=[mtl("Neutral wood",[.22,.15,.09])]
used_slots=sorted({int(i) for n in leaves for i in np.unique(tri_material(G[n]))})
assert set(used_slots)<=set(range(4)) and 0 in used_slots
D['asset']['extras']['original_leaf_material_slots']=[mnames[x] for x in mseq[leaves[0]]]
slot_to_material={}
for i in used_slots:
    addr=mseq[leaves[0]][i];slot_to_material[i]=len(D["materials"])
    D["materials"].append(mtl(["Living petiole witness","Neutral lamina","Petiole underside witness","Neutral vein hairs"][i],[[.23,.32,.12],[.32,.47,.20],[.24,.35,.13],[.33,.37,.20]][i],mnames[addr],True))
def canonical(x):return hashlib.sha256(x.tobytes()).hexdigest()
binary=bytearray()
def add(buf,ct,ty,tar,ext=False):
    raw=buf.tobytes();binary.extend(bytes((-len(binary))%4));off=len(binary);binary.extend(raw)
    vi=len(D["bufferViews"]);D["bufferViews"].append(dict(buffer=0,byteOffset=off,byteLength=len(raw),target=tar))
    ai=len(D["accessors"]);arg=dict(bufferView=vi,byteOffset=0,componentType=ct,count=len(buf),type=ty)
    if ext:arg.update(min=buf.min(0).tolist(),max=buf.max(0).tolist())
    D["accessors"].append(arg);return ai
rc={}
for i,n in enumerate(selected):
    origin=np.ascontiguousarray(V[n][:,[0,2,1]],dtype='<f4')
    origin[:,2]*=-1.
    tr=np.asarray(TRI[n],dtype='<u2')
    assert len(tr) and tr.max()<len(origin) and len(origin)<65536
    pts=origin[tr].astype(float)
    normal_faces=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    assert np.min(np.linalg.norm(normal_faces,axis=1))>1e-17,(n,'degenerate original triangle')
    norms=np.zeros(origin.shape,float)
    for k in range(3):np.add.at(norms,tr[:,k],normal_faces)
    div=np.linalg.norm(norms,axis=1)
    assert np.min(div)>1e-16,(n,'unsupported vertex normal')
    norms=np.ascontiguousarray(norms/div[:,None],dtype='<f4')
    at={"POSITION":add(origin,5126,"VEC3",34962,True),"NORMAL":add(norms,5126,"VEC3",34962)}
    observed={}
    if n in leaves:
        for field in fields:
            x=G[n][field]
            assert x.ndim in (1,2) and x.shape[0]==len(origin) and np.isfinite(x).all()
            if x.ndim==2: assert x.shape[1] in (2,3,4)
            y=np.ascontiguousarray(x,dtype='<f4')
            assert np.array_equal(y,x)
            if x.dtype==np.dtype('<f4'):assert y.tobytes()==x.tobytes()
            attr='_'+field.upper()
            at[attr]=add(y,5126,"SCALAR" if y.ndim==1 else f"VEC{y.shape[1]}",34962)
            observed[attr]={"source_field":field,"source_storage":x.dtype.str,"source_shape":list(x.shape),"source_sha256":canonical(x),"export_sha256":canonical(y)}
    prim=[];by=[]
    for j in range(4 if n in leaves else 1):
        id0=np.ascontiguousarray(tr[tri_material(G[n])==j] if n in leaves else tr,dtype='<u2')
        h=canonical(id0);by.append([j,len(id0),h])
        if not len(id0):continue
        prim.append(dict(attributes=dict(at),indices=add(id0.ravel(),5123,"SCALAR",34963),material=slot_to_material[j] if n in leaves else 0,mode=4,
                         extras={"source_slot":j,"triangle_sha256":h}))
    assert sum(a[1] for a in by)==len(tr)
    D["meshes"].append(dict(name=n,primitives=prim))
    ex=dict(native_properties[n],geometry_field_provenance=observed)
    D["nodes"].append(dict(name=n,mesh=i,extras=ex))
    rc[n]={"vertices":len(origin),"triangles":len(tr),"position_sha256":canonical(origin),"normal_sha256":canonical(norms),"primitives":by,"preserved_fields":observed}
D["scenes"]=[dict(name="Maple f160 original paired palmate shoot",nodes=list(range(5)),extras=dict(authored_frame=160,source_scene="Maple | Where the Wing Fell · origin",source_layer="Explanatory section",original_edge_seats=contacts,nonhost_zero_controls=len(negatives)))]
binary.extend(bytes((-len(binary))%4));D["buffers"]=[dict(byteLength=len(binary))]
J=json.dumps(D,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
J+=b' '*((-len(J))%4)
P=struct.pack('<4sII',b'glTF',2,28+len(J)+len(binary))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(binary),b'BIN\0')+bytes(binary)
print(json.dumps(dict(scope=scope,frame=t,glb_bytes=len(P),glb_sha256=hashlib.sha256(P).hexdigest(),meshes=rc,contacts=contacts,nonhost_zero_controls=len(negatives)),ensure_ascii=False,separators=(',',':')),file=sys.stderr)
sys.stdout.buffer.write(P)
