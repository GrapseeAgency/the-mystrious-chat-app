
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
targets=set(["Where the Wing Fell | Inherited shaft 1c73bbb2b483902c68e1709e","Where the Wing Fell | The primary root","Where the Wing Fell | Seed leaf on the left","Where the Wing Fell | Seed leaf on the right","Where the Wing Fell | Triangular first leaf L stalk","Where the Wing Fell | Triangular first leaf L","Where the Wing Fell | Triangular first leaf R stalk","Where the Wing Fell | Triangular first leaf R"])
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
names=["Where the Wing Fell | Inherited shaft 1c73bbb2b483902c68e1709e","Where the Wing Fell | The primary root","Where the Wing Fell | Seed leaf on the left","Where the Wing Fell | Seed leaf on the right","Where the Wing Fell | Triangular first leaf L stalk","Where the Wing Fell | Triangular first leaf L","Where the Wing Fell | Triangular first leaf R stalk","Where the Wing Fell | Triangular first leaf R"]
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
            if n not in ("position",".edge_verts",".corner_vert",".corner_edge"):continue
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


T=75
axis,root,left,right=names[:4]
nms=(root,axis,left,right)
# Use the exact single authored key pose, with no across-stage interpolation.
def props(name):
    _,k,p=obs[name]
    assert get(k,p,'id.lib')==0
    a=get(k,p,'id.properties')
    if not a:return {}
    k,n,p=payloads[a]
    assert k=='IDProperty' and n==1 and get(k,p,'type')==6
    first,last=get(k,p,'data.group'); cur=first;prev=0; result={}
    while cur:
        k,n,p=payloads[cur];assert k=='IDProperty' and n==1 and get(k,p,'prev')==prev
        name=get(k,p,'name');ty=get(k,p,'type');L=get(k,p,'len')
        if ty==0:
            at=get(k,p,'data.pointer');value=payloads[at][2][:L].split(b'\x00')[0].decode()
        elif ty==1:value=get(k,p,'data.val')
        elif ty==8:
            off,_,_,_,_=layout(k,p,'data.val');value=unpack('d',p,off)[0]
        else:value=None
        assert name not in result
        result[name]=value
        prev=cur;cur=get(k,p,'next')
    assert last==prev
    return result


spec={};O={};g={};w={};tri={}
for n in names:
    a,k,raw=obs[n]
    assert get(k,raw,'id.lib')==0 and get(k,raw,'type')==1 and get(k,raw,'rotmode')==1
    assert get(k,raw,'loc')==(0.,0.,0.) and get(k,raw,'size')==(1.,1.,1.)
    assert get(k,raw,'dscale')==(1.,1.,1.) and get(k,raw,'rot')==(0.,0.,0.) and get(k,raw,'drot')==(0.,0.,0.)
    assert get(k,raw,'parent')==0 and get(k,raw,'constraints')==(0,0)
    g[n]=get_geo(n)[0]; src=list(shape[n].values())
    assert src[0]['ar'].shape==g[n]['position'].shape==src[-1]['ar'].shape
    basis_match=np.array_equal(src[0]['ar'],g[n]['position'])
    visible={p:val(c,T) for p,c in action_curves[n+' [object]'].items()}
    assert visible=={'hide_render':float(n not in nms),'hide_viewport':float(n not in nms)}
    assert world_shape(n,T)[1]=={'Visible phase · 075':1.0}
    shape075=next(p['ar'] for p in src if p['name']=='Visible phase · 075')
    w[n]=shape075
    tri[n]=tri_fan(g[n])
    pv=props(n)
    mm=list(walk_mod(k,raw))
    O[n]={"source_object":n,"authored_frame":75,"single_shape_coefficient":{"Visible phase · 075":1.0},"original_shape_pose_sha256":hashlib.sha256(shape075.tobytes()).hexdigest(),"original_basis_topology_sha256":calc(g[n]),"saved_mesh_positions_match_shape_reference":basis_match,"authored_visibility":visible,"source_nonempty_properties":{i:j for i,j in pv.items() if j is not None},"source_modifier_names_not_evaluated":[p[1] for p in mm]}
assert O[axis]['source_nonempty_properties']['source_object']=='Wood 1c73bbb2b483902c68e1709e'
assert all(O[n]['source_nonempty_properties']['living_tip_seat']=='Primary rootward axis ring 2 stays the same tissue' for n in (left,right))
assert all(O[n]['source_nonempty_properties']['living_tip_seat']=='Primary rootward axis ring 5 stays the same tissue' for n in names[4:])
expected_coll={axis:'Where the Wing Fell | Inherited stem at handoff',root:'Where the Wing Fell | Radicle and laterals',left:'Where the Wing Fell | First true leaves and cotyledons',right:'Where the Wing Fell | First true leaves and cotyledons'}
scene_addr=None;scene_layers=None;C={};obj_to_name={obs[n][0]:n for n in nms}
for code,a,s,n,buf in blocks(master):
    k=order[s]
    if k=='Scene' and get(k,buf,'id.name')=='SCMaple | Where the Wing Fell · origin':
        assert scene_addr is None
        scene_addr=get(k,buf,'master_collection')
        scene_layers=get(k,buf,'view_layers')
        assert get(k,buf,'r.sfra')<=T<=get(k,buf,'r.efra')
    elif k in ('Collection','CollectionObject','CollectionChild','ViewLayer','LayerCollection') and n==1:
        assert a not in C;C[a]=(k,buf)
assert scene_addr in C
def lst(pair,typ,item):
    c,last=pair;pr=0;seen=set();ret=[]
    while c:
        assert c not in seen;seen.add(c)
        k,b=C[c];assert k==typ and get(k,b,'prev')==pr
        ret.append(get(k,b,item));pr,c=c,get(k,b,'next')
    assert last==pr
    return ret
paths={n:[] for n in nms}
def dive(a,trail,steps):
    assert a not in steps;steps=set(steps);steps.add(a)
    k,b=C[a];assert k=='Collection' and get(k,b,'id.lib')==0
    new=trail+[{'name':get(k,b,'id.name')[2:],'stored_collection_flag':get(k,b,'flag'),'old_address':a}]
    for ob in lst(get(k,b,'gobject'),'CollectionObject','ob'):
        if ob in obj_to_name:paths[obj_to_name[ob]].append(new)
    for ch in lst(get(k,b,'children'),'CollectionChild','collection'):
        dive(ch,new,steps)
dive(scene_addr,[],set())
assert all(paths[n] for n in nms)

def child_ids(pair,typ):
    x,end=pair;p=0;result=[];seen=set()
    while x:
        assert x not in seen;seen.add(x)
        k,b=C[x];assert k==typ and get(k,b,'prev')==p
        result.append(x);p,x=x,get(k,b,'next')
    assert end==p
    return result
portrait=[]
for aid in child_ids(scene_layers,'ViewLayer'):
    k,b=C[aid]
    if get(k,b,'name')=='Explanatory section':
        portrait.append((k,b))
assert len(portrait)==1
k,b=portrait[0]
def build_layer(a,trail,registry):
    k,b=C[a];assert k=='LayerCollection'
    cid=get(k,b,'collection');chain=trail+(cid,)
    assert chain not in registry
    registry[chain]=get(k,b,'flag')
    for ch in child_ids(get(k,b,'layer_collections'),'LayerCollection'):
        build_layer(ch,chain,registry)
registry={}
for lc in child_ids(get(k,b,'layer_collections'),'LayerCollection'):
    build_layer(lc,(),registry)
for n in nms:
    O[n]["scene_collection_paths"]=[]
    for trail in paths[n]:
        chain=[p["old_address"] for p in trail]
        out=[]
        for i,p in enumerate(trail):
            out.append({**{k:v for k,v in p.items() if k!='old_address'},"stored_explanatory_layer_collection_flag":registry.get(tuple(chain[:i+1]))})
        O[n]["scene_collection_paths"].append(out)
    ch=expected_coll[n]
    assert len(O[n]["scene_collection_paths"])==1
    flattened=O[n]["scene_collection_paths"][0]
    assert [g["name"] for g in flattened]==['Scene Collection',ch]
    assert [g["stored_collection_flag"] for g in flattened]==[32,0]
    assert all(g["stored_explanatory_layer_collection_flag"]==0 for g in flattened)


def seated(A,B):
    ea,eb=g[A]['.edge_verts'],g[B]['.edge_verts']
    a,b=w[A].astype(float),w[B].astype(float)
    hs=intersections(a[ea[:,0]],a[ea[:,1]],b[tri[B]])
    it=intersections(b[eb[:,0]],b[eb[:,1]],a[tri[A]])
    return dict(organ=A,support=B,organ_edges=sum(bool(x) for x in hs),support_edges=sum(bool(x) for x in it))
result=[seated(n,axis) for n in (root,left,right)]
assert [(v["organ_edges"],v["support_edges"]) for v in result]==[(6,0),(9,3),(9,3)]
assert all(np.isfinite(w[n]).all() for n in nms)
bounds=[[float(min(w[n][:,i].min() for n in nms)) for i in range(3)],[float(max(w[n][:,i].max() for n in nms)) for i in range(3)]]
assert bounds[0][2]<-.08 and bounds[1][2]>.08 and bounds[1][0]-bounds[0][0]>.035
scope="Original discrete cotyledon-stage Maple seedling plant core: actual primary root, original inherited shaft, two still-mounted seed leaves. Measured exact authored unmodified f075 geometry before Early Air geometry nodes, other native modifiers, or thin membrane Solidify. No triangular/palmate leaves, separate plumule, side roots, floor, native render, growth interpolation or application."
glTF={"asset":{"version":"2.0","generator":"Maple R11 discrete original cotyledon-stage interchange","extras":{"scope":scope,"source_commit":"5593abf167cb595431aa0c5a9ca3071004fd7b8c","source_archive_sha256":sha.hexdigest(),"source_coordinates":"metres, export X,Z,-Y","archive_mesh_hashes":{n:O[n]['original_basis_topology_sha256'] for n in nms}}},"scene":0,"scenes":[],"nodes":[],"meshes":[],"materials":[{"name":"Diagnostic stem and root","pbrMetallicRoughness":{"baseColorFactor":[.26,.20,.12,1.],"metallicFactor":0.,"roughnessFactor":.93}},{"name":"Diagnostic cotyledons","doubleSided":True,"pbrMetallicRoughness":{"baseColorFactor":[.33,.56,.18,1.],"metallicFactor":0.,"roughnessFactor":.84}}],"accessors":[],"bufferViews":[]}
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
    glTF['meshes'].append(dict(name=name,extras={"source_object":name,"triangle_diagonal":"first-corner fan","first_last_source_vertex_indices":[int(used[0]),int(used[-1])]},primitives=[dict(attributes=dict(POSITION=pos,NORMAL=nor),indices=ind,material=int(name in (left,right)),mode=4)]))
    receipt_mesh[str(n)]=dict(source_object=name,vertices=len(vertices),triangles=len(tris),sha256_position_indices_normal=hashes)
    back=vertices[:,[0,2,1]].copy();back[:,1]*=-1
    assert np.array_equal(back,V[used].astype('<f4'))
    return n


for name in nms:
    j=insert(name,w[name],tri[name])
    glTF['nodes'].append({"name":name,"mesh":j,"extras":O[name]})
glTF['scenes']=[{"name":"Maple original cotyledon seedling, authored f075","nodes":[0,1,2,3],"extras":{"frame":T,"source_scene":"Maple | Where the Wing Fell · origin","native_layer_witness":"Explanatory section","source_pose_handoff":"Discrete stored author shape; no linkage or interpolation to the separate young woody fork specimen.","expected_hidden_later_triangular_organs":[O[n]['source_object'] for n in names[4:]],"seated_source_organ_edges":result,"bounds_m":bounds}}]
binary.extend(bytes((-len(binary))%4));glTF['buffers']=[{"byteLength":len(binary)}]
G=json.dumps(glTF,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
G+=b' '*((-len(G))%4)
packet=struct.pack('<4sII',b'glTF',2,28+len(G)+len(binary))+struct.pack('<I4s',len(G),b'JSON')+G+struct.pack('<I4s',len(binary),b'BIN\x00')+bytes(binary)
for ac,h in exact.items():
    v=views[accessors[ac]['bufferView']]
    off=v['byteOffset'];raw=packet[28+len(G)+off:28+len(G)+off+v['byteLength']]
    assert hashlib.sha256(raw).hexdigest()==h
print(json.dumps(dict(scope=scope,input_archive_sha256=sha.hexdigest(),actor_identity={n:O[n] for n in nms},pose=glTF['scenes'][0]['extras'],meshes=receipt_mesh,glb_bytes=len(packet),glb_sha256=hashlib.sha256(packet).hexdigest()),separators=(',',':'),ensure_ascii=False),file=sys.stderr)
sys.stdout.buffer.write(packet)
