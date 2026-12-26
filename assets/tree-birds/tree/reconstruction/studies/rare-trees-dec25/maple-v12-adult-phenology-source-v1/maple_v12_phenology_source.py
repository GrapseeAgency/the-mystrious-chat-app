"""Japanese Maple V12 separate adult annual return: genuine source evidence.
Exact saved V11 source and original native leaf fall, no source mutation.
A new adult leaf cohort has the same actual attached mature stations,
distinct ground-conforming fall, and species-sized bud/flower/samara
anatomy from real existing twig surface IDs. Original frames1–720 remain
available unchanged; new scene authoring and native optics are separate.
"""
import sys,json,hashlib,math,re,struct,collections,runpy,random
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
V11='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54'
STOCK='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20'
AUTHOR='2b30c23e417a2071992e873be0720af569b0f9190e6bed851aaefa9717092c8c'
PURE='33a004036924bdab8d4412461e29b8b343d0976b48c742fad0dd52f8f750daf0'
DONOR='d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b'
HELPER='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
SHIFT=365
def H(a):return hashlib.sha256(a).hexdigest()
def disk(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(a):return json.dumps(a,sort_keys=True,separators=(',',':')).encode()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def unit(a):
    a=np.asarray(a,'f8');n=float(np.linalg.norm(a));assert n>1e-12;return a/n
class Reader:
    def __init__(self,p,helper):
        assert disk(p)==V11 and disk(helper)==HELPER
        api=runpy.run_path(str(helper),run_name='actual_v11_readonly_sdna');self.raw=api['decode'](p);self.blocks=list(api['blocks'](self.raw));d=next(x for x in self.blocks if x[0]==b'DNA1')
        self.N,self.T,self.S,self.SS=api['sdna'](self.raw[d[-2]:d[-1]]);self.index=collections.defaultdict(list)
        for q in self.blocks:
            if q[2]:self.index[q[2]].append(q)
        self.layout={}
    def fields(self,t):
        if t in self.layout:return self.layout[t]
        a=next(x for x in self.SS if self.T[x[0]]==t);cur=0;f={}
        for i,j in a[1]:
            n=self.N[j];sz=math.prod(int(x)for x in re.findall(r'\[(\d+)\]',n))*(8 if '*'in n else self.S[i]);f[n]=(cur,sz,self.T[i]);cur+=sz
        assert cur==self.S[a[0]],(t,cur,self.S[a[0]])
        self.layout[t]=f;return f
    def type(self,q):return self.T[self.SS[q[3]][0]]
    def ptr(self,p):return struct.unpack_from('<Q',self.raw,p)[0]
    def field_ptr(self,q,n):return self.ptr(q[-2]+self.fields(self.type(q))[n][0])
    def one(self,p,t):
        a=[q for q in self.index[p]if self.type(q)==t]
        assert a and all(self.raw[q[-2]:q[-1]]==self.raw[a[0][-2]:a[0][-1]]for q in a)
        return a[0]
    def data(self,p,n):
        a=[q for q in self.index[p]if q[0]==b'DATA'and q[1]==n];assert a and all(self.raw[q[-2]:q[-1]]==self.raw[a[0][-2]:a[0][-1]]for q in a)
        return self.raw[a[0][-2]:a[0][-1]]
    def name(self,q):return self.raw[q[-2]+40:q[-2]+106].split(b'\0',1)[0].decode()
    def txt(self,q,n):
        a,l,_=self.fields(self.type(q))[n];return self.raw[q[-2]+a:q[-2]+a+l].split(b'\0',1)[0].decode()
    def obj(self,prefix):
        a=[q for q in self.blocks if q[0]==b'OB\0\0'and self.name(q).startswith(prefix)];assert len(a)==1;return a[0]
    def chain(self,p,t):
        out=[];seen=set()
        while p:
            assert p not in seen;seen.add(p);a=self.one(p,t);out.append(a);p=self.field_ptr(a,'*next')
        return out
    def mesh(self,o):
        p=self.one(self.field_ptr(o,'*data'),'Mesh');o0=p[-2]+self.fields('Mesh')['totvert'][0];return p,struct.unpack_from('<4i',self.raw,o0)
    def mesh_poses(self,mesh,count):
        K=self.one(self.field_ptr(mesh,'*key'),'Key');off=self.fields('Key')['block'][0];p=self.ptr(K[-2]+off);poses={}
        for k in self.chain(p,'KeyBlock'):
            n=struct.unpack_from('<i',self.raw,k[-2]+self.fields('KeyBlock')['totelem'][0])[0];assert n==count
            a=self.data(self.field_ptr(k,'*data'),count*12);name=self.txt(k,'name[64]');assert name not in poses;poses[name]=np.frombuffer(a,'<f4').reshape(count,3).copy()
        return K,poses
    def point_fields(self,m,count):
        off=m[-2]+self.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',self.raw,off+self.fields('CustomData')['totlayer'][0])[0];lay=self.one(self.ptr(off),'CustomDataLayer');assert lay[1]==n*120
        fields={}
        for i in range(n):
            a=lay[-2]+i*120;name=self.raw[a+32:a+100].split(b'\0',1)[0].decode();ty=struct.unpack_from('<i',self.raw,a)[0]
            if ty==10:fields[name]=np.frombuffer(self.data(self.ptr(a+104),count*4),'<f4').copy()
        return fields
    def action(self,idblock):
        a0=self.field_ptr(idblock,'*adt')
        if not a0:return None
        a=self.one(a0,'AnimData');p=self.field_ptr(a,'*action');d=self.ptr(a[-2]+self.fields('AnimData')['drivers'][0]);assert not d
        if not p:return None
        ac=self.one(p,'bAction');rows=[]
        for f in self.chain(self.ptr(ac[-2]+self.fields('bAction')['curves'][0]),'FCurve'):
            x=self.index[self.field_ptr(f,'*rna_path')][0];path=self.raw[x[-2]:x[-1]].split(b'\0',1)[0].decode()
            offset=self.fields('FCurve')['totvert'][0];n=struct.unpack_from('<i',self.raw,f[-2]+offset)[0];bt=self.one(self.field_ptr(f,'*bezt'),'BezTriple');assert bt[1]==n*72
            rows.append(dict(data_path=path,index=struct.unpack_from('<i',self.raw,f[-2]+self.fields('FCurve')['array_index'][0])[0],actual_control_samples=[[float(v)for v in struct.unpack_from('<9f',self.raw,bt[-2]+j*72)]for j in range(n)],actual_all_bezier_handle_bytes_sha256=H(self.raw[bt[-2]:bt[-1]])))
        return dict(name=self.name(ac),curves=rows)
def leaf_authority(R):
    o=R.obj('OBOpposite leaf pairs · authored mounts');mesh,counts=R.mesh(o);assert counts==(3306,0,0,0)
    key,poses=R.mesh_poses(mesh,3306);assert len(poses)==27
    fields=R.point_fields(mesh,3306);assert set(fields)=={'leaf_open','leaf_release','leaf_early','leaf_size','leaf_phase','leaf_azimuth','finish_mature_blade_weight'}
    assert all(np.isfinite(a).all()for a in list(poses.values())+list(fields.values()))
    assert min(fields['leaf_open'])==46 and max(fields['leaf_open'])==344 and min(fields['leaf_release'])==540 and max(fields['leaf_release'])==596
    mounted=poses['Authored pose 480']
    assert all(np.array_equal(mounted,poses[f'Authored pose {f:03d}'])for f in (366,420,480,510))
    for f in (645,680,720):assert np.all(poses[f'Authored pose {f:03d}'][:,2]==np.float32(.014))
    # Native exact biological graph linkage; later native author must
    # redirect only season timers in a new group, not wind/age timers.
    m=R.one(R.ptr(o[-2]+R.fields('Object')['modifiers'][0]),'NodesModifierData');g=R.one(R.field_ptr(m,'*node_group'),'bNodeTree')
    assert R.name(g)=='NTTrue instanced blade, wind, seasonal stop and fall'
    nodes=R.chain(R.ptr(g[-2]+R.fields('bNodeTree')['nodes'][0]),'bNode');links=R.chain(R.ptr(g[-2]+R.fields('bNodeTree')['links'][0]),'bNodeLink');assert len(nodes)==74
    names={x[2]:R.txt(x,'name[64]')for x in nodes};links0=[]
    for l in links:
        a=names[R.field_ptr(l,'*fromnode')];b=names[R.field_ptr(l,'*tonode')];x=R.txt(R.one(R.field_ptr(l,'*fromsock'),'bNodeSocket'),'identifier[64]');y=R.txt(R.one(R.field_ptr(l,'*tosock'),'bNodeSocket'),'identifier[64]');links0.append([a,x,b,y])
    time=[x for x in links0 if x[:2]==['Scene Time','Frame']]
    assert set(tuple(x[2:])for x in time)=={('Math.003','Value'),('Math.008','Value'),('Map Range','Value'),('Map Range.001','Value'),('Map Range.002','Value'),('Map Range.003','Value'),('Map Range.004','Value'),('Math.031','Value'),('Map Range.005','Value')}
    info=next(a for a in nodes if names[a[2]]=='Object Info');a=next(x for x in R.chain(R.ptr(info[-2]+R.fields('bNode')['inputs'][0]),'bNodeSocket')if R.txt(x,'name[64]')=='Object')
    sv=R.one(R.field_ptr(a,'*default_value'),'bNodeSocketValueObject');prototype=R.one(R.field_ptr(sv,'*value'),'Object')
    assert R.name(prototype)=='OBOriginal Slot01 3D surface → bounded spatial LOD'
    pm,pc=R.mesh(prototype);ptr=R.field_ptr(pm,'**mat');b=R.index[ptr][0];assert b[1]==24;materials=[]
    for i in range(3):
        m=R.one(R.ptr(b[-2]+8*i),'Material');tree=R.one(R.field_ptr(m,'*nodetree'),'bNodeTree');a=R.action(tree);assert a and len(a['curves'])==1 and a['curves'][0]['data_path']=='nodes["Value"].outputs[0].default_value'
        src=a['curves'][0]['actual_control_samples'];assert len(src)==9 and [x[3]for x in src]==[1.,105.,190.,378.,423.,510.,552.,604.,720.]
        materials.append(dict(material=R.name(m)[2:],original_action=a,actual_shifted_all_bezier_time_handles=[[v+(SHIFT if j in (0,3,6) else 0)for j,v in enumerate(x)]for x in src]))
    action=R.action(key);assert action and len(action['curves'])==26
    return dict(object_name=R.name(o)[2:],mesh_dimensions=counts,poses=poses,fields=fields,links=links0,scene_time_links=time,prototype=R.name(prototype)[2:],prototype_mesh_dimensions=pc,material_actions=materials,key_action=action)
def new_leaf_poses(leaf,grade):
    old=leaf['poses'];A=old['Authored pose 480'].astype('f8');E=old['Authored pose 720'].astype('f8');L=len(A);assert L==3306
    # Deterministically different yearly lateral wind, while no extra
    # movement occurs to a real attached station. Once fallen, actual
    # terrain contact is preserved rather than a single flat z-plane.
    drift=[]
    for i in range(L):
        rng=random.Random(97317+i*3791);a=math.tau*rng.random();r=rng.uniform(.025,.145)
        drift.append((r*math.cos(a)+.028,r*math.sin(a)-.015))
    drift=np.asarray(drift,'f8');target=E.copy();target[:,:2]+=drift;target[:,2]=[grade(x,y)+.0026 for x,y in target[:,:2]]
    end=np.linalg.norm(E-A,axis=1);assert np.min(end)>1e-5
    poses={};witness=[]
    for n,v in old.items():
        frame=1 if n=='Basis'else int(n.split()[-1]);P=v.astype('f8')
        if frame<=510:new=A.copy()
        else:
            same=np.all(P==A,axis=1);u=np.clip(np.linalg.norm(P-A,axis=1)/end,0,1);f=smooth(u)
            new=P.copy();new[:,:2]+=drift*f[:,None]
            # keep new cohort open/attached EXACTLY at actual mounted
            # station until first real old flight displacement at that site.
            land=np.array([grade(x,y)+.0026 for x,y in new[:,:2]],'f8')
            rest=np.clip((.085-P[:,2])/.071,0.,1.);new[:,2]=np.where(same,P[:,2],np.maximum(land,P[:,2]+(land-.014)*smooth(rest)))
            new[same]=A[same]
            if frame>=645:new=target.copy()
            assert np.array_equal(new[same],A[same]) or frame>=645
        new=new.astype('<f4');assert np.isfinite(new).all()
        if frame<=510:assert new.tobytes()==old['Authored pose 480'].tobytes()
        if frame>=645:assert max(abs(float(p[2])-grade(float(p[0]),float(p[1]))-.0026)for p in new)<2e-7
        poses[n]=new;witness.append(dict(shape_key=n,source_frame=frame,new_adult_year_timeline_frame=frame+SHIFT if frame>1 else None,source_original_exact_shape_sha256=H(v.tobytes()),new_source_shape_sha256=H(new.tobytes()),attached_exact_mature_station_count=int(np.sum(np.all(new==A.astype('<f4'),axis=1)))))
    assert poses['Authored pose 720'].tobytes()!=old['Authored pose 720'].tobytes()
    data=b''.join(a.tobytes()for a in poses.values())
    return poses,data,witness
def support_sites(base,R,stock):
    F7=runpy.run_path(str(base/'japanese-maple-structural-v8-1/maple_v8_forensic.py'),run_name='verified_v7_source')
    donor,anc,L,oldposes,terrain,tf,_,_,api=F7['load'](base/'japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend',base/'japanese-maple/maple-native-author-input.json',base/'maple-metadata-proof/clean_native_fileselect_metadata.py',base/'japanese-maple-structural-v7/author_structural_maple.py')
    sys.path.insert(0,str(base/'japanese-maple-structural-v9'));import maple_v9_skin as S
    wood=R.obj('OBMaple V11 · organic living fork and roots');mesh,dims=R.mesh(wood);assert dims[:3]==(53505,99797,49971)
    K,poses=R.mesh_poses(mesh,53505);h=hashlib.sha256()
    for n,v in poses.items():h.update(n.encode());h.update(v.tobytes())
    assert len(poses)==15 and h.hexdigest()==stock['actual_native_readback']['actual_new_pose_sha256']
    V=list(poses.values())[-1].astype('f8');cache=base/'japanese-maple/v11-native-expectations';q=json.loads((cache/'source-proof.json').read_bytes());assert disk(cache/'source-proof.json')==PURE
    assert (cache/'wood-poses.f32').read_bytes()==b''.join(v.tobytes()for v in poses.values())
    F=json.loads((cache/'wood-faces.json').read_bytes());assert H(js(F))==stock['actual_native_readback']['actual_new_topology_sha256'];visible=set(i for f in F for i in f)
    c=collections.Counter(x['i']for x in donor['stations']);kids=collections.defaultdict(list)
    for i,(_,p,t)in enumerate(anc):
        if p>=0:kids[p].append((i,t))
    candidates=[]
    for i,a in enumerate(donor['stems']):
        if a.get('leader')or c[i]==0 or any(t>.78 for j,t in kids[i]):continue
        off,n,s=L[i]
        if n<3 or s<4 or not set(range(off+(n-2)*s,off+n*s))<=visible:continue
        cc=S.centers(L,V,i);rr=S.rad(S.ring(L,V,i,n-2));length=S.chord(cc);h=cc[-1,2]
        if not(.00035<rr<.008 and .020<length<.38 and h>.3):continue
        rng=random.Random(113818+i*929);k=int(rng.random()*s)%s;kk=(k+s//2)%s;assert s%2==0
        a0=off+(n-2)*s+k;a1=off+(n-2)*s+kk;last=off+(n-1)*s+k
        assert {a0,a1,last}<=visible
        tangent=unit(cc[-1]-cc[-2]);rad0=unit(V[a0]-cc[-2]);rad1=unit(V[a1]-cc[-2]);assert float(rad0@rad1)<-.85
        candidates.append(dict(axis=i,actual_axis_id=anc[i][0],actual_parent_axis=anc[i][1],actual_terminal_center_m=cc[-1].tolist(),actual_terminal_twig_radius_m=rr,actual_local_twig_length_m=length,actual_existing_leaf_site_count=c[i],actual_original_ring_count=n,actual_original_ring_sides=s,actual_bud_opposite_surface_indices=[a0,a1],actual_bud_opposite_surface_seats_m=[V[a0].tolist(),V[a1].tolist()],actual_bud_outward_directions=[unit(.84*r+.42*tangent).tolist()for r in (rad0,rad1)],actual_terminal_flower_support_index=last,actual_terminal_flower_surface_seat_m=V[last].tolist(),actual_terminal_orientation_previous_index=a0,actual_terminal_tangent_direction=tangent.tolist(),actual_half_pendent_cluster_direction=unit(.68*tangent+np.array([0.,0.,-.72])).tolist()))
    assert len(candidates)==133 and all(c['actual_terminal_twig_radius_m']<.001 for c in candidates)
    # Real scattered existing shoots. Sequence selects varied genuine
    # canopy regions, not extra proxies or a uniform shell of flowers.
    pool=list(candidates);flower=[];rng=random.Random(81_422)
    while len(flower)<40:
        if not flower:q=min(pool,key=lambda x:abs(x['actual_terminal_center_m'][2]-1.25))
        else:
            vals=np.array([min(float(np.linalg.norm(np.asarray(x['actual_terminal_center_m'])-np.asarray(y['actual_terminal_center_m'])))for y in flower)for x in pool])
            score=vals*(.87+.26*np.array([rng.random()for _ in pool]));q=pool[int(np.argmax(score))]
        pool.remove(q);flower.append(q)
    chosen={r['axis']for r in flower};assert len(chosen)==40
    for i,q in enumerate(flower):
        q['cluster_prototype_variant']=i%3;q['actual_potential_fertile_pairs']=4+(i%3);q['actual_year_spring_offset_frames']=(i*7)%13-6
    return candidates,flower,S.grade_function(terrain,tf)
# True-scale native organ meshes, generated in local metres. These
# are geometry sources (not images, glyphs or broad decorative planes).
PALETTE={
 'bud_core':(.115,.044,.035,1),'bud_scale':(.20,.062,.051,1),'bud_papery_margin':(.30,.176,.104,1),
 'peduncle':(.19,.25,.088,1),'pedicel':(.24,.32,.10,1),
 'sepal':(.29,.051,.063,1),'petal':(.60,.48,.35,1),'disk':(.28,.38,.106,1),
 'filament':(.49,.40,.25,1),'anther':(.55,.37,.106,1),'ovary':(.24,.38,.099,1),'style':(.45,.28,.147,1),
 'nutlet':(.25,.37,.097,1),'samara_wing':(.40,.48,.16,1),'samara_edge':(.25,.34,.105,1),'samara_vein':(.30,.40,.14,1)
}
def basis(axis):
    a=unit(axis);w=np.array((0.,0.,1.))if abs(a[2])<.90 else np.array((0.,1.,0.));u=unit(np.cross(a,w));v=unit(np.cross(a,u));return a,u,v
class Mesh:
    def __init__(self):self.v=[];self.f=[];self.m=[]
    def vertex(self,p):
        assert np.isfinite(p).all();self.v.append([float(x)for x in p]);return len(self.v)-1
    def face(self,f,mat):
        assert mat in PALETTE and len(f)>=3 and len(set(f))==len(f)and min(f)>=0 and max(f)<len(self.v)
        self.f.append(list(f));self.m.append(mat)
    def tube(self,centers,radii,mat,sides=6):
        centers=np.asarray(centers,'f8');assert len(centers)==len(radii)>=2 and all(r>0 for r in radii)
        loops=[]
        for j,(p,r)in enumerate(zip(centers,radii)):
            a,u,v=basis(centers[min(j+1,len(centers)-1)]-centers[max(j-1,0)])
            loops.append([self.vertex(p+r*(u*math.cos(k*math.tau/sides)+v*math.sin(k*math.tau/sides)))for k in range(sides)])
        self.face(loops[0][::-1],mat)
        for a,b in zip(loops,loops[1:]):
            for i in range(sides):self.face([a[i],a[(i+1)%sides],b[(i+1)%sides],b[i]],mat)
        self.face(loops[-1],mat);return loops
    def ellipsoid(self,p,axis,length,radius,mat,sides=8,rings=5,other=None):
        a,u,v=basis(axis);p=np.asarray(p,'f8');other=radius if other is None else other
        bottom=self.vertex(p-a*length/2);rows=[]
        for j in range(1,rings):
            z=(j/rings)*math.pi-math.pi/2;rows.append([self.vertex(p+a*(length*.5*math.sin(z))+math.cos(z)*(u*(radius*math.cos(k*math.tau/sides))+v*(other*math.sin(k*math.tau/sides))))for k in range(sides)])
        top=self.vertex(p+a*length/2)
        for k in range(sides):self.face([bottom,rows[0][(k+1)%sides],rows[0][k]],mat)
        for a,b in zip(rows,rows[1:]):
            for k in range(sides):self.face([a[k],a[(k+1)%sides],b[(k+1)%sides],b[k]],mat)
        for k in range(sides):self.face([rows[-1][k],rows[-1][(k+1)%sides],top],mat)
    def blade(self,p,axis,plane,length,widths,thick,curve,mat):
        a=unit(axis);u=unit(np.asarray(plane)-a*float(a@plane));n=unit(np.cross(a,u));p=np.asarray(p,'f8');rows=[]
        # An actual gently curved two-sided thin surface with closed edge,
        # never a billboard. Nonzero narrow endpoints avoid zero area.
        for j,w in enumerate(widths):
            t=j/(len(widths)-1);c=p+a*length*t+n*(curve*length*math.sin(math.pi*t))
            rows.append(([self.vertex(c+u*(w*k)+n*(thick*.5+.15*w*(1.-k*k)))for k in (-1.,0.,1.)],[self.vertex(c+u*(w*k)+n*(-thick*.5+.15*w*(1.-k*k)))for k in (-1.,0.,1.)]))
        for j in range(len(rows)-1):
            t,b=rows[j];r,s=rows[j+1]
            for k in range(2):
                self.face([t[k],t[k+1],r[k+1],r[k]],mat);self.face([b[k+1],b[k],s[k],s[k+1]],mat)
            self.face([t[0],r[0],s[0],b[0]],mat);self.face([t[2],b[2],s[2],r[2]],mat)
        for k in range(2):
            a,b=rows[0];self.face([a[k+1],a[k],b[k],b[k+1]],mat)
            a,b=rows[-1];self.face([a[k],a[k+1],b[k+1],b[k]],mat)
        return rows
    def pack(self,kind,metadata):
        v=np.asarray(self.v,'f8');assert len(v)>0 and len(self.f)==len(self.m) and np.isfinite(v).all()
        # Every source face must retain true nonzero metric area.
        min_area=1e6
        for f in self.f:
            p=v[f];a=sum(np.linalg.norm(np.cross(p[j]-p[0],p[j+1]-p[0]))/2 for j in range(1,len(p)-1))
            assert a>1e-15,(kind,a,f);min_area=min(min_area,a)
        return dict(kind=kind,vertices_m=self.v,faces=self.f,face_materials=self.m,actual_bounds_m=[v.min(0).tolist(),v.max(0).tolist()],actual_vertex_count=len(v),actual_face_count=len(self.f),actual_minimum_face_area_m2=float(min_area),**metadata)
def bud_prototype():
    m=Mesh();a=np.array((0.,0.,1.));m.tube([[0,0,z]for z in (0,.0006,.0013,.0020,.0028,.00335)],[.00032,.00076,.00084,.00070,.00040,.00008],'bud_core',10)
    for j in range(5):
        z=.00015+j*.00048
        for side in (0,1):
            angle=j*math.pi/2+side*math.pi+.12*j;rad=np.array([math.cos(angle),math.sin(angle),0.]);t=np.array([-math.sin(angle),math.cos(angle),0.]);start=rad*(.00043-.000027*j)+a*z
            ax=unit(a*.90+rad*(.38-.04*j));length=.00163-.00013*j
            m.blade(start,ax,t,length,[.000055,.00032,.00039,.00027,.00006],.000032,.18,'bud_scale')
            # Fine papery outer border along a physically tiny scale edge.
            m.tube([start+t*.00025, start+ax*length*.56+t*.00029,start+ax*length*.92+t*.00008],[.000025,.000020,.000012],'bud_papery_margin',4)
    return m.pack('opposite lateral winter bud',dict(actual_scale_pairs=5,actual_outer_scale_count=10,actual_anatomical_length_m=.00335,material_notes='Small conical purplish-red bud, not terminal spruce bud.'))
def cluster_layout(variant):
    counts=(12,15,17);n=counts[variant];fertile=4+variant;roots=[];ped=[]
    rng=random.Random(42071+variant*311)
    for i in range(4):
        a=math.tau*(i+variant*.15)/4;rad=np.array([math.cos(a),math.sin(a),0.]);roots.append(np.array([0.,0.,.012])+rad*rng.uniform(.005,.009)+np.array([0,0,rng.uniform(.001,.004)]))
    chosen=set(np.argsort([rng.random()for _ in range(n)])[:fertile].tolist())
    for i in range(n):
        k=i%4;b=roots[k];a=math.tau*(i/1.61803398875+variant*.18);radi=np.array([math.cos(a),math.sin(a),0.]);vertical=rng.uniform(-.0018,.003);d=unit(radi+np.array([.2*math.cos(k),.1*math.sin(k),vertical/.003+.15]))
        length=rng.uniform(.0042,.0059);p=b+d*length
        ped.append(dict(index=i,primary=k,root=b.tolist(),flower_center_m=p.tolist(),axis=d.tolist(),actual_pedicel_m=length,fertile=i in chosen))
    assert len(chosen)==fertile and all(.003<=x['actual_pedicel_m']<=.006 for x in ped)
    return roots,ped
def cluster_stems(m,variant,roots,ped,fruit=False):
    m.tube([[0,0,0],[.0007,-.0004,.006],[0,0,.012]],[.00043,.00034,.00023],'peduncle',7)
    ids={x['primary']for x in ped if x['fertile']or not fruit}
    for i,b in enumerate(roots):
        if i in ids:m.tube([[0,0,.012],b],[.00024,.00014],'peduncle',6)
    for q in ped:
        if not fruit or q['fertile']:m.tube([q['root'],q['flower_center_m']],[.000145,.000075],'pedicel',5)
def flower_cluster(variant):
    roots,rows=cluster_layout(variant);m=Mesh();cluster_stems(m,variant,roots,rows)
    for q in rows:
        p=np.asarray(q['flower_center_m'],'f8');a,u,v=basis(q['axis'])
        m.ellipsoid(p+a*.0004,a,.0007,.0008,'disk',10,4)
        for k in range(5):
            theta=math.tau*k/5;rad=u*math.cos(theta)+v*math.sin(theta);side=unit(np.cross(a,rad))
            # Five longer red-purple sepals and five smaller pale petals.
            m.blade(p+rad*.00042,unit(a*.55+rad*.83),side,.0030,[.00006,.00050,.00043,.00023,.00004],.000046,.09,'sepal')
            theta+=math.pi/5;rad=u*math.cos(theta)+v*math.sin(theta);side=unit(np.cross(a,rad))
            m.blade(p+a*.00028+rad*.00034,unit(a*.83+rad*.55),side,.0019,[.000045,.00037,.00048,.00043,.00007],.000036,.13,'petal')
        for k in range(8):
            a0=math.tau*k/8+.1;rad=u*math.cos(a0)+v*math.sin(a0);b0=p+a*.00042+rad*.00038;filament=.00195 if q['fertile']else .00325;end=b0+a*filament+rad*.00040
            m.tube([b0,(b0+end)*.5,end],[.000042,.000040,.000035],'filament',5);m.ellipsoid(end,a,.00046,.00016,'anther',6,4)
        if q['fertile']:
            m.ellipsoid(p+a*.00082,a,.00125,.00058,'ovary',8,5)
            for sign in (-1,1):m.tube([p+a*.00130,p+a*.00192+u*sign*.00045,p+a*.00220+u*sign*.00069],[.00007,.000062,.000056],'style',5)
    q=m.pack(f'half-pendulous real flower corymb variant {variant}',dict(actual_flower_count=len(rows),actual_fertile_bisexual_flowers=sum(x['fertile']for x in rows),actual_staminate_flowers=sum(not x['fertile']for x in rows),actual_five_sepals_and_five_petals_per_flower=True,actual_eight_stamens_per_flower=True,actual_flower_station_rows=rows))
    assert .010<q['actual_bounds_m'][1][2]<.041
    return q
def single_samara(m,p,axis,plane,scale=1.):
    p=np.asarray(p,'f8');a=unit(axis);u=unit(np.asarray(plane)-a*float(a@plane));n=unit(np.cross(a,u))
    # Nutlet roughly 4 mm; true thin leading margin and gently curved
    # papery elongated wing, overall member around 14 mm.
    m.ellipsoid(p+a*.0021*scale,a,.0040*scale,.00142*scale,'nutlet',9,6,.00113*scale)
    b=p+a*.00315*scale;length=.0108*scale
    widths=np.asarray([.00028,.00165,.00222,.00225,.00195,.00131,.00052,.00009])*scale
    local=m.blade(b,a,u,length,widths,.00010*scale,.075,'samara_wing')
    lead=[b+a*length*j/7+u*widths[j]+n*(.075*length*math.sin(math.pi*j/7))for j in range(8)]
    m.tube(lead,[.00012*scale*(1.-.70*j/7)for j in range(8)],'samara_edge',5)
    for k in (2,3,4,5):
        t=k/7;l=k*.1;root=b+a*(length*t*.78)+u*(widths[k]*.67)+n*.00007*scale
        end=b+a*(length*t)+u*(-widths[k]*.70)+n*(.075*length*math.sin(math.pi*t)+.00008*scale)
        m.tube([root,(root+end)*.5,end],[.000033*scale,.000027*scale,.000016*scale],'samara_vein',4)
    return dict(base_m=p.tolist(),axis=a.tolist(),wing_plane_vector=u.tolist(),actual_nutlet_length_m=.004*scale,actual_member_length_m=.014*scale)
def fruit_cluster(variant):
    roots,rows=cluster_layout(variant);m=Mesh();cluster_stems(m,variant,roots,rows,True);pairs=[]
    for q in rows:
        if not q['fertile']:continue
        p=np.asarray(q['flower_center_m'],'f8');a,u,v=basis(q['axis']);p=p+a*.0011
        m.tube([q['flower_center_m'],p],[.000075,.00010],'pedicel',5)
        angle=111.+((q['index']*7+variant*11)%18);half=math.radians(angle/2)
        # Paired mericarps have a genuinely obtuse angle and independent
        # convex nutlets; each later separates/autorotates as one wing.
        d1=unit(a*math.cos(half)+u*math.sin(half));d2=unit(a*math.cos(half)-u*math.sin(half))
        x=single_samara(m,p,d1,v);y=single_samara(m,p,d2,v);actual_angle=math.degrees(math.acos(float(np.clip(d1@d2,-1.,1.))))
        assert actual_angle>100 and actual_angle<140
        pairs.append(dict(fertile_flower_index=q['index'],actual_paired_support_p_m=p.tolist(),actual_initial_fertile_flower_center_m=q['flower_center_m'],actual_wing_angle_deg=actual_angle,members=[x,y]))
    assert len(pairs)==4+variant
    return m.pack(f'exact fertile flower pedicels, attached paired samaras variant {variant}',dict(actual_double_samara_count=len(pairs),actual_fertile_source_flower_centers_exact=True,actual_fertile_pair_rows=pairs,actual_individual_wings=len(pairs)*2))
def separate_samara():
    m=Mesh();q=single_samara(m,np.zeros(3),np.array((0.,0.,1.)),np.array((1.,0.,0.)))
    return m.pack('separated one actual samara mericarp',dict(actual_identical_attached_member_geometry=q))
def derive(base):
    base=Path(base);old=base/'japanese-maple/native-author-guarded-structural-v11';master=old/'Japanese-Maple-Structural-V11.blend';stock=old/'reopen-proof.json';author=old/'author-proof.json';helper=base/'maple-metadata-proof/clean_native_fileselect_metadata.py'
    assert disk(master)==V11 and master.stat().st_size==37043638 and disk(stock)==STOCK and disk(author)==AUTHOR and disk(base/'japanese-maple/maple-native-author-input.json')==DONOR
    p=json.loads(stock.read_bytes());assert p['independent_reopen']and p['native_sha256']==V11
    R=Reader(master,helper);leaf=leaf_authority(R);candidates,flower,grade=support_sites(base,R,p);new,leafblob,observations=new_leaf_poses(leaf,grade)
    bud=bud_prototype();flowers=[flower_cluster(i)for i in range(3)];fruit=[fruit_cluster(i)for i in range(3)];single=separate_samara()
    for i,(a,b)in enumerate(zip(flowers,fruit)):
        for q in b['actual_fertile_pair_rows']:
            r=a['actual_flower_station_rows'][q['fertile_flower_index']];assert r['fertile']and q['actual_initial_fertile_flower_center_m']==r['flower_center_m']
    # Every new flower/fruit uses one of the exact existing 133 terminal
    # twig sites. The same stem and opposite bud vertices are retained.
    source_flower_count=sum(flowers[s['cluster_prototype_variant']]['actual_flower_count']for s in flower);source_pair_count=sum(fruit[s['cluster_prototype_variant']]['actual_double_samara_count']for s in flower)
    # Potential detached members: native author will bind the *actual*
    # evaluated world attachment at the indicated release, not a static
    # approximation from the source rest point. Ground destination source
    # is explicitly varied and on real old terrain. No identical footage.
    flight=[]
    for site in flower:
        variant=site['cluster_prototype_variant'];tip=np.asarray(site['actual_terminal_flower_surface_seat_m']);rng=random.Random(880061+site['axis']*727)
        for pair in fruit[variant]['actual_fertile_pair_rows']:
            for i,member in enumerate(pair['members']):
                release=937+(int(rng.random()*27));wind=np.asarray([rng.uniform(.08,.34),rng.uniform(-.23,.23),0.]);end=tip+wind;end[2]=grade(end[0],end[1])+.004
                duration=int(np.clip(round(24*math.sqrt(max(.08,tip[2]-end[2]))*2.12),18,105))
                assert release+duration<=1085 and abs(end[2]-grade(end[0],end[1])-.004)<1e-10
                flight.append(dict(source_axis=site['axis'],actual_fertile_flower_index=pair['fertile_flower_index'],mericarps_member=i,actual_local_pair_support_p_m=pair['actual_paired_support_p_m'],actual_local_member_attachment_m=member['base_m'],actual_local_member_wing_axis=member['axis'],release_frame=release,flight_duration_frames=duration,actual_ground_destination_world_source_m=end.tolist(),actual_second_year_distinct_wind_drift_m=wind.tolist(),actual_native_first_worldpoint_must_match_evaluated_attachment=True,actual_measured_terrain_contact_required=True))
    assert len(flight)==source_pair_count*2
    nodes=dict(actual_original_graph_scene_time_links=leaf['scene_time_links'],new_separate_copy_annual_scene_frame_shift=365,redirect_only_actual_geometry_phase_value_sockets=['Map Range','Map Range.001','Map Range.002','Map Range.003','Map Range.004'],preserve_exact_true_elapsed_wind_and_wood_age_sockets=['Math.003','Math.008','Math.031','Map Range.005'])
    full={ 'adult-leaf-poses.f32':leafblob,
      'adult-organ-prototypes.json':(json.dumps(dict(palette_linear_rgb=PALETTE,winter_bud=bud,small_flower_clusters=flowers,paired_fruit_clusters=fruit,separate_identical_single_wing=single),sort_keys=True,separators=(',',':'))+'\n').encode(),
      'adult-real-source-sites.json':(json.dumps(dict(actual_133_existing_opposed_bud_sites=candidates,actual_40_existing_inflorescence_support_sites=flower,actual_separated_samara_flight_site_plans=flight),sort_keys=True,separators=(',',':'))+'\n').encode() }
    A=leaf['fields'];original=leaf['poses'];act=leaf['key_action'];fieldrows={k:dict(count=len(v),sha256=H(v.tobytes()),min=float(v.min()),max=float(v.max()))for k,v in A.items()}
    old_late=original['Authored pose 720'];assert np.all(old_late[:,2]==np.float32(.014)) and not np.array_equal(old_late,new['Authored pose 720'])
    receipt=dict(scope='V12 source-only authentic separate adult-year leaf return and reproductive/vegetative anatomy, preserving V11 exact. No native author, evaluator, render, final realism or app acceptance.',original_V11_master_sha256=V11,original_V11_author_sha256=AUTHOR,original_V11_stock_sha256=STOCK,source_original_leaf_and_camera_digest=p['actual_exact_original_leaves_sha256'],actual_existing_leaf_mount_count=3306,actual_two_early_only_leaf_mounts=int(np.sum(A['leaf_early']==1.)),actual_3304_adult_source_leaf_mounts=int(np.sum(A['leaf_early']==0.)),actual_original_leaf_pose_count=27,actual_original_leaf_scalar_fields=fieldrows,actual_original_f1_through720_preserved_in_existing_source=True,actual_original_f720_all_3306_leaves_are_ground_points=True,actual_original_f366_f420_f480_f510_all3306_mature_mounts_bitexact=True,actual_native_leaf_geometry_graph_linkage=nodes,actual_original_leaf_group_links_sha256=H(js(leaf['links'])),actual_existing_leaf_prototype=leaf['prototype'],actual_original_leaf_prototype_dims=leaf['prototype_mesh_dimensions'],actual_original_leaf_key_action=act,actual_new_leaf_material_copies_with_exact_shifted_bezier_time_handles=leaf['material_actions'],actual_new_adult_leaf_pose_records=observations,actual_new_leaf_year_frame_span=[721,1085],actual_previous_original_fall_never_reused_as_new_mounted_positions=True,actual_133_true_existing_terminal_twig_bud_supports=len(candidates),actual_opposite_lateral_buds=len(candidates)*2,actual_40_true_original_terminal_flower_sites=len(flower),actual_true_species_sized_flower_count=source_flower_count,actual_true_paired_samara_count=source_pair_count,actual_separate_wing_flight_plans=len(flight),source_D9_like_native_support_sampling_required=True,source_biological_evidence=[dict(url='https://www.efloras.org/florataxon.aspx?flora_id=2&taxon_id=200013064',authority='Flora of China, Acer palmatum',application='Opposite conical small purplish winter buds, five scale pairs; small half-pendulous 10–20-flowered clusters, flowers with leaves; five modest pale petals and red sepals, 8 stamens, paired small wings obtuse.'),dict(url='https://vicflora.rbg.vic.gov.au/flora/taxon/283b2e3a-db31-4db1-a845-d732610df06e',authority='Royal Botanic Gardens Victoria, VicFlora',application='Semi-pendent terminal inflorescences, pedicel3–6mm, sepals~3mm, 8 stamens, nutlet~4mm and wing member up to1.5cm; genuine species size rather than exaggerated bloom.')],actual_organ_meshes=[dict(kind=x['kind'],vertices=x['actual_vertex_count'],faces=x['actual_face_count'],bounds_m=x['actual_bounds_m'],minimum_face_area_m2=x['actual_minimum_face_area_m2'])for x in [bud,*flowers,*fruit,single]],local_source_files=[dict(name=n,bytes=len(x),sha256=H(x))for n,x in full.items()])
    assert receipt['actual_two_early_only_leaf_mounts']==2 and receipt['actual_3304_adult_source_leaf_mounts']==3304 and len(flight)>300
    return receipt,full
if __name__=='__main__':
    assert len(sys.argv)in (2,3);base=Path(sys.argv[1]);q,data=derive(base)
    if len(sys.argv)==3:
        o=Path(sys.argv[2]);assert o==base/'japanese-maple/v12-adult-phenology-expectations' and not o.exists();o.mkdir(mode=0o700)
        for n,b in data.items():
            with (o/n).open('xb')as f:f.write(b)
            assert disk(o/n)==H(b)
    print(json.dumps(q,sort_keys=True,indent=2))
