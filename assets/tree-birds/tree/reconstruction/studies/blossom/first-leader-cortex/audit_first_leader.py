"""Reproduce a stored-cage anatomy study of the exact published R11 Profile.
Run: python audit_first_leader.py EXACT.blend
Dependencies: NumPy, zstandard. Stdout JSON only. No Blender, network or source edits.
"""
import hashlib, json, re, struct, sys, zstandard
from pathlib import Path
src=Path(sys.argv[1])
with src.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053'
with src.open('rb') as f:
    with zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True) as nf: data=nf.read()
assert data[:12]==b'BLENDER-v403'
view=memoryview(data)
blocks=[]; at=12
while at<len(data):
    code,size,ptr,dna,count=struct.unpack_from('<4sIQII',data,at);at+=24
    assert size<=len(data)-at and size>=0
    blocks.append((code,size,ptr,dna,count,at));at+=size
    if code==b'ENDB':break
assert at==len(data), (at,len(data))
ptrs={b[2]:b for b in blocks if b[2]}
head=next(b for b in blocks if b[0]==b'DNA1')
i=head[-1]
def magic(v):
    global i
    assert data[i:i+4]==v,(data[i:i+4],v);i+=4
def num(fmt):
    global i
    x=struct.unpack_from('<'+fmt,data,i)[0];i+=struct.calcsize(fmt);return x
def strings(n):
    global i
    r=[]
    for _ in range(n):
        j=data.index(0,i);r.append(data[i:j].decode());i=j+1
    i+=(4-(i-head[-1])%4)%4
    return r
magic(b'SDNA');magic(b'NAME');N=strings(num('I'));magic(b'TYPE');T=strings(num('I'));magic(b'TLEN');L=[num('H') for _ in T];i+=(4-(i-head[-1])%4)%4
magic(b'STRC');D={}
for _ in range(num('I')):
    ix=num('H');nf=num('H');fields={};off=0
    for _ in range(nf):
        ti=num('H');ni=num('H');n=N[ni]
        isptr='*' in n
        k=re.match(r'^[*(]*([a-zA-Z_0-9]+)',n)[1]
        dims=[int(s) for s in re.findall(r'\[(\d+)\]',n)]
        length=8 if isptr else L[ti]
        for z in dims:length*=z
        fields[k]=(off,T[ti],n,isptr,length);off+=length
    D[T[ix]]=(L[ix],fields,off)
def field(typ,k):
    sz,fields,end=D[typ];assert sz==end,(typ,sz,end)
    return fields[k]
def offset(typ,k):return field(typ,k)[0]
def p(typ,a,k):
    assert field(typ,k)[3],(typ,k)
    return struct.unpack_from('<Q',data,a+offset(typ,k))[0]
def ub(a):return ptrs[a][-1] if a else None
def lit(a,l=256):
    if not a:return None
    end=data.index(0,a,min(len(data),a+l))
    return data[a:end].decode('utf8','replace')
def name(typ,a):return lit(a+offset(typ,'id')+offset('ID','name'),66)
def intr(a,typ,k,fmt='i'):
    return struct.unpack_from('<'+fmt,data,a+offset(typ,k))[0]
def lb(a,typ,k):
    return p('ListBase',a+offset(typ,k),'first')
def nodes(addr,q):
    assert len(q)<10000
    seen=set()
    while addr:
        assert addr not in seen,(addr,len(seen));seen.add(addr)
        a=ub(addr);yield addr,a;addr=p(q,a,'next')
def safe_path(addr):
    if not addr:return None
    return lit(ub(addr),min(ptrs[addr][1],1024))
def targetid(addr):
    if not addr:return None
    return lit(ub(addr)+offset('ID','name'),66)

from collections import Counter
import numpy as np

MASTER='ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053'
ROOT='TRUNK'
SCION='Scion | extending apical tip'
COLLAR='Yoshino | first leader integration'
SOFT='Living Seam | soft shoulders on evaluated wood'
TAPER='Living Seam | quiet original ring taper'
HEEL='First leader | seat eleven scion heel vertices'

def raw_attribute(m,kind,n,dt):
    found=[]
    for domain in ('vdata','edata','pdata','ldata'):
        cd=m+offset('Mesh',domain)
        base=ub(p('CustomData',cd,'layers'))
        for j in range(intr(cd,'CustomData','totlayer')):
            a=base+j*D['CustomDataLayer'][0]
            if lit(a+offset('CustomDataLayer','name'),68)==kind:
                found.append((p('CustomDataLayer',a,'data'),domain))
    (addr,domain),=found
    b=ptrs[addr]
    assert b[1]==n*np.dtype(dt).itemsize,(kind,b[1],n)
    return np.frombuffer(data,dtype=dt,count=n,offset=b[-1]).copy(),domain

def object_record(nm):
    (b,)=tuple(b for b in blocks if b[0]==b'OB\0\0' and name('Object',b[-1])=='OB'+nm)
    a=b[-1]
    assert not p('Object',a,'parent') and not p('ID',a+offset('Object','id'),'lib')
    for k,target in {'loc':(0.,)*3,'dloc':(0.,)*3,'rot':(0.,)*3,'drot':(0.,)*3,
                     'size':(1.,)*3,'dsize':(0.,)*3}.items():
        assert struct.unpack_from('<3f',data,a+offset('Object',k))==target
    assert intr(a,'Object','rotmode','h')==1 and intr(a,'Object','restrictflag','h')==0
    m=ub(p('Object',a,'data'))
    assert not p('ID',m+offset('Mesh','id'),'lib')
    nv,nt,ne,nc=(intr(m,'Mesh',k) for k in ('totvert','totpoly','totedge','totloop'))
    bptr=ptrs[p('Mesh',m,'poly_offset_indices')]
    assert bptr[1]==(nt+1)*4
    offs=np.frombuffer(data,dtype='<i4',count=nt+1,offset=bptr[-1])
    ids,dom=raw_attribute(m,'.corner_vert',nc,'<i4')
    assert dom=='ldata' and 0<=ids.min()<=ids.max()<nv and offs[0]==0 and offs[-1]==nc
    ed,dom=raw_attribute(m,'.edge_verts',2*ne,'<i4')
    assert dom=='edata' and 0<=ed.min()<=ed.max()<nv
    xyz,dom=raw_attribute(m,'position',3*nv,'<f4')
    assert dom=='vdata' and np.isfinite(xyz).all()
    mods=[];groups={}
    for _,q in nodes(lb(a,'Object','modifiers'),'ModifierData'):
        ty=intr(q,'ModifierData','type')
        group=p('NodesModifierData',q,'node_group') if ty==57 else None
        gn=targetid(group)[2:] if group else None
        mods.append([lit(q+offset('ModifierData','name'),64),ty,intr(q,'ModifierData','mode'),gn])
        if gn:groups[gn]=group
    return a,m,xyz.reshape(-1,3).astype(np.float64),ed.reshape(-1,2),[tuple(ids[s:e]) for s,e in zip(offs[:-1],offs[1:])],mods,groups

def graph(address):
    a=ub(address)
    assert not p('ID',a+offset('bNodeTree','id'),'lib') and not p('bNodeTree',a,'adt')
    def node(a):return lit(a+offset('bNode','name'),64)
    def sid(a):return lit(a+offset('bNodeSocket','identifier'),64)
    def default(s):
        t=lit(s+offset('bNodeSocket','idname'),64)
        r=ub(p('bNodeSocket',s,'default_value'))
        if not r:return None
        t=t.replace('NodeSocketFloatFactor','NodeSocketFloat').replace('NodeSocketFloatDistance','NodeSocketFloat')
        st='bNodeSocketValue'+t[10:]
        if t=='NodeSocketObject':return targetid(p(st,r,'value'))[2:]
        if t=='NodeSocketString':return lit(r+offset(st,'value'),1024)
        if t=='NodeSocketVector':return list(struct.unpack_from('<3f',data,r+offset(st,'value')))
        if t in ('NodeSocketInt','NodeSocketFloat'):return intr(r,st,'value','i' if t=='NodeSocketInt' else 'f')
        return None
    ns={}
    for _,n in nodes(lb(a,'bNodeTree','nodes'),'bNode'):
        nn=node(n)
        assert nn not in ns
        ns[nn]={'type':lit(n+offset('bNode','idname'),64),'operation':intr(n,'bNode','custom1','h'),
                'defaults':{sid(s):x for _,s in nodes(lb(n,'bNode','inputs'),'bNodeSocket') if (x:=default(s)) is not None}}
    ls=set()
    for _,l in nodes(lb(a,'bNodeTree','links'),'bNodeLink'):
        ls.add(tuple(reader(ub(p('bNodeLink',l,k))) for k,reader in
                     (('fromnode',node),('fromsock',sid),('tonode',node),('tosock',sid))))
    return ns,ls

def close(x,expected):return abs(x-expected)<1e-7

def alignments(points,edge_points,donor,faces,flip):
    """Strict transverse crossing inside each stored TRI/QUAD; no cap/n-gon hit credit."""
    tags=[]
    for i,row in enumerate(faces):
        if len(row) not in (3,4):continue
        a=row[flip:]+row[:flip] if len(row)==4 else row
        tags.extend((i,a[0],x,y) for x,y in zip(a[1:-1],a[2:]))
    tags=np.array(tags)
    A=donor[tags[:,1]];U=donor[tags[:,2]]-A;V=donor[tags[:,3]]-A
    hits={}
    for j,(ia,ib) in enumerate(edge_points):
        start=points[ia];d=points[ib]-start
        c=np.cross(d,V); det=np.einsum('ij,ij->i',U,c); good=abs(det)>1e-16
        inv=np.divide(1,det,out=np.zeros_like(det),where=good)
        q=start-A; b0=np.einsum('ij,ij->i',q,c)*inv; w=np.cross(q,U)
        b1=w@d*inv; s=np.einsum('ij,ij->i',V,w)*inv
        for k in np.flatnonzero(good&(s>1e-5)&(s<1-1e-5)&(b0>1e-5)&(b1>1e-5)&(b0+b1<1-1e-5)):
            hits[j,int(tags[k,0])]=float(s[k])
    return hits

def digest(vals):
    return hashlib.sha256(json.dumps(vals,ensure_ascii=False,sort_keys=True,separators=(',',':'),
                                     allow_nan=False).encode()).hexdigest()

records={n:object_record(n) for n in (COLLAR,ROOT,SCION)}
_,cm,C,CE,CF,mods,groups=records[COLLAR]
assert (len(C),len(CE),len(CF))==(176,330,156) and list(groups)==[TAPER,SOFT,'Yoshino R9 | A Crown Open to the Sky']
assert all(r[2]&3==3 for r in mods)
edge_use=Counter(tuple(sorted((i,j))) for row in CF for i,j in zip(row,row[1:]+row[:1]))
original_edges={tuple(sorted(map(int,e))) for e in CE}
assert len(original_edges)==len(CE) and set(edge_use)==original_edges and all(v==2 for v in edge_use.values())
seen={0}
while True:
    visit=seen|{v for (x,y) in original_edges if x in seen or y in seen for v in (x,y)}
    if visit==seen:break
    seen=visit
assert len(seen)==len(C)
course,domain=raw_attribute(cm,'living_seam_course',len(C),'<f4')
taper,dt=raw_attribute(cm,'living_seam_radial_taper',len(C),'<f4')
assert domain==dt=='vdata' and all(len(set(course[i:i+22]))==1 for i in range(0,len(C),22))
assert np.allclose(course[::22],np.linspace(0,1,8),rtol=0,atol=1e-7)
channels={}
for k in ('first_leader_rest_fibres','yd_cork_chart','yd_cork_tissue'):
    x,dm=raw_attribute(cm,k,len(C)*3,'<f4')
    assert dm=='vdata' and np.isfinite(x).all()
    channels[k]={'count':len(C),'sha256_le_f32':hashlib.sha256(x.tobytes()).hexdigest()}
s,sl=graph(groups[SOFT])
rules=(('Object Info',ROOT,'Raycast'),('Object Info.001',SCION,'Raycast.001'))
for owner,donor,ray in rules:
    assert s[owner]['type']=='GeometryNodeObjectInfo' and s[owner]['defaults']['Object']==donor
    assert s[ray]['type']=='GeometryNodeRaycast' and close(s[ray]['defaults']['Ray Length'],.014)
    assert (owner,'Geometry',ray,'Target Geometry') in sl
    assert any(n==ray and sock=='Is Hit' for n,sock,_,_ in sl)
assert s['Named Attribute']['defaults']['Name']=='living_seam_course'
ramp=s['Map Range.010']['defaults']
assert (ramp['From Min'],ramp['From Max'],ramp['To Min'],ramp['To Max'])==(1.,6.,0.,1.)
assert s['Blur Attribute']['defaults']['Iterations']==2
assert {('Scene Time','Frame','Map Range.010','Value'),('Map Range.010','Result','Math.022','Value_001'),
        ('Math.022','Value','Vector Math.007','Scale'),('Vector Math.007','Vector','Set Position','Offset'),
        ('Set Position','Geometry','Delete Geometry','Geometry'),('Delete Geometry','Geometry','Group Output','Socket_1')}<=sl
t,tl=graph(groups[TAPER])
assert t['Named Attribute']['defaults']['Name']=='living_seam_radial_taper'
assert len([k for k,v in t.items() if v['type']=='GeometryNodeSampleIndex'])==22
_,sm,S,_,_,_,sg=records[SCION]
assert len(S)==66
h,hl=graph(sg[HEEL])
idx=sorted(v['defaults']['Index'] for v in h.values() if v['type']=='GeometryNodeSampleIndex')
assert idx==list(range(11)) and h['Math']['operation']==15 and h['Math']['defaults']['Value_001']==11
assert h['Vector Math.010']['operation']==10 and close(h['Vector Math.010']['defaults']['Scale'],1/11)
assert h['Vector Math.011']['operation']==1
assert h['Vector Math.012']['operation']==10 and h['Vector Math.012']['defaults']['Scale']==-0.5
assert {('Index','Index','Math','Value'),('Position','Position','Vector Math.011','Vector'),
        ('Vector Math.010','Vector','Vector Math.011','Vector_001'),
        ('Vector Math.011','Vector','Vector Math.012','Vector'),
        ('Math','Value','Set Position','Selection'),('Vector Math.012','Vector','Set Position','Offset')}<=hl
radius=np.linalg.norm(S[:11]-S[:11].mean(axis=0),axis=1)

contacts={}
for donor in (ROOT,SCION):
    _,_,P,_,F,_,_=records[donor]
    a=alignments(C,CE,P,F,0);b=alignments(C,CE,P,F,1)
    same=sorted(a.keys()&b.keys())
    assert len({j for j,_ in same})>=10
    positions=[float(course[CE[j,0]]+(course[CE[j,1]]-course[CE[j,0]])*a[j,i]) for j,i in same]
    contacts[donor]={'strict_stable_source_edge_count':len({j for j,_ in same}),
                     'strict_stable_source_edge_face_pairs':len(same),
                     'distinct_donor_faces':len({i for _,i in same}),
                     'course_range':[min(positions),max(positions)],
                     'edge_face_pairs_sha256':digest(same)}

out={'scope':'Actual original editable undistorted cages and exact authored modifier dependencies only. '
             'Not evaluated f52, final seam contact under movement, shade, render, continuous growth, or app evidence.',
     'master_sha256':MASTER,'master_commit':'c1730ce0712c385bc1778e29a13493690ae19f9a',
     'anatomy':'Yoshino original first growing-leader living cortex seats on stored trunk and apical scion surfaces.',
     'actors':{k:{'vertices':len(r[2]),'edges':len(r[3]),'faces':len(r[4]),'author_stack':r[5]} for k,r in records.items()},
     'stored_collar':{'connected_closed_edge_manifold':True,'rings':8,'vertices_per_ring':22,
                      'taper_factors':list(map(float,taper[::22])),'point_channels':channels},
     'stored_transverse_sided_contacts':contacts,
     'graph_sha256':{SOFT:digest([s,sorted(sl)]),TAPER:digest([t,sorted(tl)]),HEEL:digest([h,sorted(hl)])},
     'authored_raycast':{'gauntlet_m':.014,'frame_activation_ramp':[1,6],'donors':[ROOT,SCION],'blur_iterations':2},
     'scion_heel':{'selected_original_indices':idx,'stored_radius_m':[float(radius.min()),float(radius.max())],
                   'authored_radial_scale':.5,'predicted_after_first_modifier_m':[float(radius.min()/2),float(radius.max()/2)]},
     'native_launched':False,'master_saved':False}
print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
