"""D10 Picea pungens juvenile shoot and bole source after actual D9 optics.
New short interwhorl living shoots on exact existing younger axis surfaces,
separate quadrangular incurved individual needles (no enlarged foliage),
and additive continuous metric taper. Earlier D9 needles, 3110 axes, 7 roots,
5488 adult sprays, clocks and optics are retained. No native launch here.
"""
import sys,json,hashlib,math,random,collections,runpy,importlib.util,struct
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'spruce-d8-juvenile-anatomy-v1'));import spruce_d8_geometry as D8
D9='6bfd43e2e57769f5be4bb55633551d212bee6adca0fb4843299e9848e86bde60'
AUTHOR='cd91ef1825559b112007bff3e72838a53c4eb4fb206424aad7be59195aaeea8f'
STOCK='9fc22ddb5bdd86d11e3eab50f4139be988d41b092f0fa7cc12642de61bd76e7b'
ROOT='34914168fa1119d2585ec5de6dabb1d1116f53aaf941c8764c7f38b4eee4ef59'
LIFE='e7836116e3f7c1940ecda29b8d167ccc3e52943c724f6e22f5bc17a718336690'
NEEDLE='e85837e1b86ba53dd0b880f6827e786a2d2a0edeab9a2ed7736a3707af06f868'
RGB='da0c5d050bd0ed29d9a639ff3056926ec60af2371ceb29e75fd3f47bb74babab'
PARSE='9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f'
HELPER='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
D6=D8.MANIFEST
AGES=D8.AGES
GOLDEN=math.pi*(3-math.sqrt(5))
def H(x):return hashlib.sha256(x).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def unit(q):
    x=np.asarray(q,dtype='f8');n=np.linalg.norm(x);assert n>1e-12;return x/n
def lerp(a,b,t):return (1-t)*a+t*b
def smooth(x):x=float(np.clip(x,0,1));return x*x*(3-2*x)
def frame(z):
    z=unit(z);x=unit(np.cross((0.,0.,1.)if abs(z[2])<.90 else (0.,1.,0.),z));y=unit(np.cross(z,x));R=np.array([x,y,z]).T;assert abs(np.linalg.det(R)-1)<1e-10;return R

def exact_authority(base):
    s=base/'colorado-blue-spruce';p=s/'native-author-guarded-d9-import-anchored';master=p/'Colorado-Blue-Spruce-Native-D9.blend';assert disk(master)==D9 and master.stat().st_size==28245063
    files=[('author-proof.json',AUTHOR),('verify-source/proof.json',STOCK),('verify-root/proof.json',ROOT),('verify-root-lifecycle/proof.json',LIFE),('verify-needle/proof.json',NEEDLE)]
    for n,h in files:assert disk(p/n)==h and json.loads((p/n).read_bytes())['native_sha256']==D9
    opt=s/'native-structural-scout-d9/young-root-neck-needle-matched-d9-f43';receipt=opt/'safe-archive/archive-receipt.json';r=json.loads(receipt.read_bytes());assert r['native_pixel_sha256']==RGB and r['source_frame']==43 and r['source_native_sha256']==D9
    ep=opt/'native-exposures.jsonl';q=[json.loads(x)for x in ep.read_text().splitlines()];assert q[-1]['complete'] and q[-2]['source_frame']==43;fig=q[-2]['native_proof'];assert abs(fig['age_years']-2.8)<1e-5 and fig['local_day']==100. and fig['actual_direct_visible_needle_count']==533 and fig['actual_existing_linked_sprays']==2 and fig['actual_pre_post_camera_equal']
    png=opt/'young-root-neck-needle-matched-d9-f43-f0043.png';assert disk(png)==q[-2]['raw_png_sha256']
    b=base/'colorado-blue-spruce/revision-d6';m=b/'checks/source-checkpoint.json';assert disk(m)==D6
    z=json.loads(m.read_bytes());assert all(disk(b/r['path'])==r['sha256']and (b/r['path']).stat().st_size==r['bytes']for r in z['paths'])
    sys.path.insert(0,str(b/'Source'));from architecture import build;import continuity_wood as W
    P=build('spruce');B=W.blueprint(P,'spruce');assert len(P.axes)==3110 and len(P.main)==32 and len(B['rings'])==306
    d8=s/'d8-native-expectations';pr=json.loads((d8/'source-proof.json').read_bytes());cache=(d8/'juvenile-shape-keys.f32').read_bytes();assert H(cache)==pr['local_cache'][0]['sha256'] if isinstance(pr['local_cache'],list)else H(cache)==pr['local_cache']['sha256']
    old=next(r for r in pr['source_actual_additive_key_records']if r['native_object']=='Wood continuous bole · shared annual rings');assert old['vertices']==len(B['thin'])==306*32
    return dict(P=P,B=B,master=master,needle=json.loads((p/'verify-needle/proof.json').read_bytes()),old=old,cache=cache,source_optic_sha=disk(ep),source_optic_png_sha=disk(png),source_optic_archive_receipt_sha=disk(receipt),source_optic=fig)

def exact_native_needle(base,master):
    p=base/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';helper=base/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(p)==PARSE and disk(helper)==HELPER and disk(master)==D9
    spec=importlib.util.spec_from_file_location('exact_readonly_sdna',p);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);R=object.__new__(module.Reader)
    api=runpy.run_path(str(helper),run_name='exact_D9_readonly_sdna');R.raw=api['decode'](master);R.blocks=list(api['blocks'](R.raw));d=next(x for x in R.blocks if x[0]==b'DNA1');R.N,R.T,R.S,R.SS=api['sdna'](R.raw[d[-2]:d[-1]]);R.index=collections.defaultdict(list)
    for q in R.blocks:
        if q[2]:R.index[q[2]].append(q)
    R.layout={};o=R.obj('OBD8 exact individual needle prototype');mesh,counts=R.mesh(o);assert counts==(24,44,22,88)
    off=mesh[-2]+R.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',R.raw,off+R.fields('CustomData')['totlayer'][0])[0];lay=R.one(R.ptr(off),'CustomDataLayer');assert lay[1]==n*120
    pos=[]
    for i in range(n):
        a=lay[-2]+i*120;name=R.raw[a+32:a+100].split(b'\0',1)[0].decode();ty=struct.unpack_from('<i',R.raw,a)[0]
        if name=='position':assert ty==48;pos.append(R.data(R.ptr(a+104),24*12))
    assert len(pos)==1;actual=np.frombuffer(pos[0],'<f4').reshape(24,3).astype('f8')
    expect=[]
    for j in range(6):
        t=j/5;rad=.037*(1-t)**.52+.0016
        for i in range(4):
            a=.78+i*math.tau/4;expect.append([rad*math.cos(a),rad*.89*math.sin(a)+.076*t*t,t])
    assert f32(expect)==pos[0]
    # Exact old geometry remains in its original native prototype. New small
    # twig needles derive from its same authentic quadrangular six rings,
    # with a little species-appropriate sabre curvature and slender midbody.
    return actual,H(pos[0])

def inherited_trunk(c,age):
    B=c['B'];T=np.asarray(B['thin'],'<f4').astype('f8');F=np.asarray(B['full'],'<f4').astype('f8');q=c['old'];assert H(f32(T))==q['original_basis_sha256']
    old=T+(F-T)*D8.radial_gain(age)
    for j,k in enumerate(q['keys']):
        raw=c['cache'][k['offset_bytes']:k['offset_bytes']+k['bytes']];assert H(raw)==k['sha256'] and k['age']==AGES[j]
        a=np.frombuffer(raw,'<f4').astype('f8').reshape(-1,3);old+=(a-T)*D8.weight(j,age)
    return old

def corrected_pose(c,old,age):
    P,B=c['P'],c['B'];out=old.copy();sc=D8.world_scales(P,age);active=[j for j,r in enumerate(B['rings'])if P.axes[r['owner']].birth<age and sc[r['owner']]>.0001];last=max(active);H0=float(np.mean(old[last*32:last*32+32,2]));strength=smooth((age-.62)/1.0)*(1-smooth((age-8.5)/11.))
    if strength==0:return out
    # Keep the two exact basal ring sockets, all root geometry, and the
    # existing terminal bud-support ring. Interior taper becomes visible
    # gradually with age. Do not recenter or change Hook/branch ancestry.
    # Native seat motion follows exactly the same sampled trunk vertices.
    raw=[];desired=[]
    for j in active:
        R=old[j*32:(j+1)*32];v=R.mean(0);rad=float(np.mean(np.linalg.norm(R-v,axis=1))*sc[B['rings'][j]['owner']]);raw.append(rad)
        t=max(0.,(v[2]-.035)/max(.12,H0));reduction=.32*strength*smooth(t/.52)*(1-smooth((t-.82)/.18));desired.append(rad*(1-reduction)if j>=2 and j<last else rad)
    # Prevent a new bulge when the taper blends back to the original live
    # meristem. Only the previously active source rings are corrected.
    for k in range(len(active)-2,0,-1):
        j=active[k]
        if j<2:continue
        desired[k]=max(desired[k],min(raw[k],desired[k+1]*1.008))
    for j,rad,want in zip(active,raw,desired):
        if j<2 or j==last:continue
        a=j*32;R=old[a:a+32];center=R.mean(0);out[a:a+32]=center+(R-center)*(want/rad)
    assert np.array_equal(out[:64],old[:64])and np.array_equal(out[last*32:(last+1)*32],old[last*32:(last+1)*32]);assert np.max(np.abs(out.reshape(-1,32,3).mean(1)-old.reshape(-1,32,3).mean(1)))<1e-10
    return out

def weighted_source(c):
    B=c['B'];T=np.asarray(B['thin'],'<f4').astype('f8');data=[];rows=[];offset=0
    for i,a in enumerate(AGES[:-1]):
        old=inherited_trunk(c,a);new=corrected_pose(c,old,a);K=(T+(new-old)).astype('<f4');raw=K.tobytes();assert raw[:64*12]==f32(T[:64]);data.append(raw);rows.append(dict(age=a,index=i,key_name='D10 natural juvenile bole taper %05.2f'%a,driver_expression=D8.expr(i),offset_bytes=offset,bytes=len(raw),sha256=H(raw)));offset+=len(raw)
    allb=b''.join(data);obs=[]
    for a in (.85,1.10,1.35,1.75,2.10,2.45,2.8,3.15,3.75,4.5,5.2,6.2,7.5,9.5,12.,15.,18.,19.5,34.2):
        old=inherited_trunk(c,a);z=old.copy();sc=D8.world_scales(c['P'],a)
        for i,r in enumerate(rows):
            K=np.frombuffer(allb[r['offset_bytes']:r['offset_bytes']+r['bytes']],'<f4').astype('f8').reshape(-1,3);z+=(K-T)*D8.weight(i,a)
        delta=z-old;assert np.array_equal(z[:64],old[:64])and np.max(np.abs(z.reshape(-1,32,3).mean(1)-old.reshape(-1,32,3).mean(1)))<2e-7
        if a>=19.5:assert np.array_equal(old,z)
        active=[]
        for j,r in enumerate(B['rings']):
            b=c['P'].axes[r['owner']]
            if b.birth>=a or sc[b.id]<.05:continue
            R=old[j*32:(j+1)*32];W=z[j*32:(j+1)*32];u=R.mean(0);v=W.mean(0);ra=float(np.mean(np.linalg.norm(R-u,axis=1))*sc[b.id]);rb=float(np.mean(np.linalg.norm(W-v,axis=1))*sc[b.id]);active.append(dict(ring=j,owner=b.id,source_ring_t=r['t'],source_world_rest_height_m=float(u[2]),native_source_approx_D9_radius_m=ra,additive_D10_radius_m=rb))
        obs.append(dict(age=a,actual_all_original_baseline_64_root_socket_vertices_bitexact=True,actual_source_max_ring_center_nonmovement_m=float(np.max(np.abs(delta.reshape(-1,32,3).mean(1)))),actual_native_mature_correction_exact_zero=a>=19.5,actual_source_active_taper_rows=active))
    y=next(q for q in obs if q['age']==2.8);r=y['actual_source_active_taper_rows'];mid=next(x for x in r if x['ring']==12);assert mid['additive_D10_radius_m']<mid['native_source_approx_D9_radius_m']*.81 and r[-1]['additive_D10_radius_m']==r[-1]['native_source_approx_D9_radius_m']
    return allb,rows,obs

class ShootMesh:
    def __init__(self):self.V=[];self.F=[];self.M=[];self.P=[];self.birth=[];self.retire=[];self.base=[];self.kind=[]
    def vertex(self,v,birth,retire,base,kind):self.V.append(np.asarray(v).tolist());self.birth.append(birth);self.retire.append(retire);self.base.append(np.asarray(base).tolist());self.kind.append(kind)
    def face(self,f,mat):self.F.append(tuple(f));self.M.append(mat)
    def tube(self,centers,radii,sides,birth,retire,mat,kind=0):
        n=len(centers);offset=len(self.V);V=[]
        for j,(p,r)in enumerate(zip(centers,radii)):
            tang=unit(centers[min(n-1,j+1)]-centers[max(0,j-1)]);R=frame(tang)
            ring=[]
            for k in range(sides):
                a=math.tau*k/sides;r0=r*(1+.035*math.sin(3*a+.8*j));q=p+R[:,0]*(r0*math.cos(a))+R[:,1]*(r0*math.sin(a));self.vertex(q,birth,retire,p,kind);ring.append(q)
            V.append(ring)
        for j in range(n-1):
            for k in range(sides):self.face((offset+j*sides+k,offset+j*sides+(k+1)%sides,offset+(j+1)*sides+(k+1)%sides,offset+(j+1)*sides+k),mat)
        self.face(tuple(offset+k for k in reversed(range(sides))),mat);self.face(tuple(offset+(n-1)*sides+k for k in range(sides)),mat)
        return np.asarray(V)
    def needle(self,p,basis,old,length,bend,slender,birth,retire,shade):
        off=len(self.V);T=old.reshape(6,4,3);C=T.mean(1);Z=T.copy()
        for j in range(6):
            t=j/5;d=bend*math.sin(math.pi*t)**2
            Z[j]=C[j]+(T[j]-C[j])*(1-(1-slender)*math.sin(math.pi*t));Z[j,:,1]+=d
        assert np.array_equal(Z[0],T[0])and np.allclose(Z[-1],T[-1],atol=1e-16)
        W=(Z.reshape(-1,3)*length)@basis.T+p
        for v in W:self.vertex(v,birth,retire,p,1)
        for j in range(5):
            for k in range(4):self.face((off+j*4+k,off+j*4+(k+1)%4,off+(j+1)*4+(k+1)%4,off+(j+1)*4+k),shade)
        self.face(tuple(off+k for k in (3,2,1,0)),shade);self.face(tuple(off+k for k in (20,21,22,23)),shade)
        base=W[:4].mean(0);tip=W[-4:].mean(0);assert np.linalg.norm(base-p)<1e-12 and abs(np.linalg.norm(tip-base)-length*np.linalg.norm(C[-1]-C[0]))<1e-12
        return dict(vertex_start=off,actual_source_needle_base_m=p.tolist(),actual_metric_length_m=float(np.linalg.norm(tip-base)),birth=birth,retire=retire,material=shade,curvature_offset_in_unit_length=bend)
    def pack(self):
        V=np.asarray(self.V,'f4');faces=self.F;assert len(V)==len(self.birth)==len(self.retire)==len(self.base)==len(self.kind)and len(faces)==len(self.M)and all(np.isfinite(V.ravel()))
        minbase=float('inf')
        for f in faces:
            p=V[list(f)].astype('f8');s=sum(np.linalg.norm(np.cross(p[j]-p[0],p[j+1]-p[0]))/2 for j in range(1,len(p)-1));minbase=min(minbase,s)
        assert minbase>1e-13
        return dict(vertices_m=V.tolist(),faces=faces,face_material_index=self.M,actual_organ_birth=self.birth,actual_organ_retirement=self.retire,actual_organ_base_m=self.base,actual_organ_kind=self.kind,native_vertex_count=len(V),native_face_count=len(faces),actual_minimum_face_area_m2=minbase,actual_exact_vertex_f32_sha256=H(f32(V)),actual_face_sha256=H(js(faces)))

def twig_plan(c,old):
    P,B=c['P'],c['B'];T=np.asarray(B['full'],'f8');out=[];protos=[];seq=0
    for year in range(7):
        host=P.axes[P.main[year]];assert host.role=='leader';ring=[j for j,r in enumerate(B['rings'])if r['owner']==host.id];times=[B['rings'][j]['t']for j in ring];rng=random.Random(640307+year*1877);qty=3 if year in (0,1,3,5)else 2
        for j in range(qty):
            t=(.23,.49,.70)[j]+rng.uniform(-.044,.044);t=min(.73,max(times[0]+.035,t));ix=next(k for k in range(len(times)-1)if times[k]<=t<=times[k+1]);v=(t-times[ix])/(times[ix+1]-times[ix]);r0,r1=ring[ix],ring[ix+1];abc=GOLDEN*seq+.44*year+rng.uniform(-.21,.21);seq+=1
            A=T[r0*32:(r0+1)*32];Z=T[r1*32:(r1+1)*32];C=lerp(A.mean(0),Z.mean(0),v);rad=lerp(A,Z,v)-C;target=np.array([math.cos(abc),math.sin(abc),0.]);k=int(np.argmax(rad@target));r=unit(rad[k]);tan=unit(Z.mean(0)-A.mean(0));z=unit(r*math.cos(.15+.12*rng.random())+tan*math.sin(.15+.12*rng.random()));basis=frame(z)
            # Real site on exactly indexed longitudinal edge of same old
            # trunk surface; root stock later binds it to evaluated wood.
            seat=lerp(A[k],Z[k],v);i0=r0*32+k;i1=r1*32+k
            birth=year+1.14+j*.071+rng.uniform(0,.038);assert birth>host.birth+host.extension
            # Do not add another major whorl. Natural interwhorl twig is
            # shorter than the original first scaffold, staggered and light.
            length=rng.uniform(.029,.050)*(1+.105*year)*(.94+.07*j);width=rng.uniform(.00063,.00104)*(1+.06*year);endbirth=birth+.42+rng.uniform(0,.14);drop=birth+rng.uniform(9.8,13.8);drop=min(drop,18.8);assert drop>endbirth+6
            m=ShootMesh();n=9;cs=[];radii=[]
            for q in range(n):
                t2=q/(n-1);theta=(rng.uniform(.005,.015) if q==0 else .012);cs.append(np.array([math.sin(math.pi*t2)*length*.055*(1 if j%2 else -1),length*(.085*t2*t2+.025*math.sin(2*math.pi*t2)),length*t2-width*.62*(1-smooth(t2/.18))]));radii.append(width*(.16+.84*(1-t2)**.86)*(1+.17*math.exp(-((t2-.105)/.11)**2)))
            assert cs[0][2]<0 and radii[-1]<radii[0]/4;W=m.tube(cs,radii,8,birth,drop,0);ns=[];N=max(12,round(length/.0018))
            for u in range(N):
                t2=.13+.83*(u+.53+rng.uniform(-.16,.16))/N;ix=int(t2*(n-1));frac=t2*(n-1)-ix;A2,Z2=W[ix],W[ix+1];center=lerp(A2.mean(0),Z2.mean(0),frac);rr=lerp(A2,Z2,frac)-center;tan2=unit(cs[ix+1]-cs[ix]);rb=frame(tan2);phi=u*GOLDEN+abc+rng.uniform(-.16,.16);want=rb[:,0]*math.cos(phi)+rb[:,1]*math.sin(phi);side=int(np.argmax(rr@want));p=lerp(A2[side],Z2[side],frac);radial=unit(p-center);pitch=rng.uniform(.42,.83);direct=unit(radial*math.cos(pitch)+tan2*math.sin(pitch));R=frame(direct)
                L=rng.uniform(.0118,.0237)*(1-.12*max(0.,(t2-.81)/.19));born=birth+.045+.23*t2+rng.uniform(0,.036);ret=min(drop-.38,born+rng.uniform(4.6,7.0));bend=rng.uniform(.035,.075);slender=rng.uniform(.80,.94);shade=1+(u+j+year)%3
                y=m.needle(p,R,old,L,bend,slender,born,ret,shade);y.update(actual_source_twig_ring0=ix,actual_source_twig_ring1=ix+1,actual_source_twig_ring_side=side,actual_source_twig_ring_fraction=frac,actual_spruce_individual_quadrangular_needle=True);ns.append(y)
            # True small vegetative terminal bud, not a flat cut or large
            # ornamental sphere. Local bud remains at the same twig tip.
            tip=cs[-1];tangent=unit(cs[-1]-cs[-2]);budL=rng.uniform(.0023,.0035);budR=rng.uniform(.00056,.00082);budcs=[tip+tangent*budL*t for t in (0,.28,.65,1.)];m.tube(budcs,[budR*.63,budR,budR*.66,budR*.06],7,birth+.31,drop-.18,4,2)
            q=m.pack();name='D10 actual interwhorl twig %02d'%len(out);q['name']=name;q['actual_real_source_needle_sites']=ns;q['actual_stem_ring_count']=n;q['actual_stem_sides']=8;q['actual_true_twig_base_overlap_m']=width*.62;q['actual_real_tip_bud_length_m']=budL;q['actual_real_curved_primary_wood_centerline_m']=[x.tolist()for x in cs];q['actual_stem_radial_profile_m']=radii
            out.append(dict(name=name,actual_original_host_axis=host.id,actual_original_host_parent=host.parent,actual_original_source_ring0=r0,actual_original_source_ring1=r1,actual_original_surface_index0=i0,actual_original_surface_index1=i1,actual_original_edge_fraction=v,actual_original_source_surface_position_m=seat.tolist(),actual_host_relative_axis_frame=basis.tolist(),actual_birth_age_years=birth,actual_full_extension_age_years=endbirth,actual_twigs_short_lived_under_original_later_crown_retire_age=drop,actual_twig_length_m=length,actual_twig_base_radius_m=width,actual_needle_count=N,actual_real_previous_axis_unchanged=True))
            protos.append(q)
    assert len(out)==len(protos)==18;assert all(q['actual_twig_length_m']<.1 and q['actual_twig_base_radius_m']<.002 for q in out)
    return out,protos

def life(rows,protos):
    obs=[]
    for age in (.85,1.35,1.75,2.1,2.45,2.8,3.15,4.5,6.2,9.5,12.,15.,18.,19.5,34.2):
        active=[];needles=[]
        for q,m in zip(rows,protos):
            if not q['actual_birth_age_years']<age<q['actual_twigs_short_lived_under_original_later_crown_retire_age']:continue
            grow=smooth((age-q['actual_birth_age_years'])/(q['actual_full_extension_age_years']-q['actual_birth_age_years']))*(1-smooth((age-(q['actual_twigs_short_lived_under_original_later_crown_retire_age']-1.4))/1.4));assert 0<grow<=1.;active.append(q['name'])
            for s in m['actual_real_source_needle_sites']:
                if not s['birth']<age<s['retire']:continue
                opening=smooth((age-s['birth'])/.21)*(1-smooth((age-s['retire']+.48)/.48));needles.append((s['actual_metric_length_m']*opening*grow,s['actual_metric_length_m']))
        obs.append(dict(age_years=age,actual_distinct_interwhorl_minor_shoot_count=len(active),actual_individual_needle_count=len(needles),actual_individual_open_needle_count=sum(x>.005 for x,y in needles),actual_maximum_new_needle_length_m=max((x for x,y in needles),default=0.),actual_new_woody_shoot_ids=active,actual_native_original_adult_source_required_exact=a_ge(age,19.5)))
    y=next(r for r in obs if r['age_years']==2.8);assert y['actual_distinct_interwhorl_minor_shoot_count']==6 and 80<y['actual_individual_open_needle_count']<210 and y['actual_maximum_new_needle_length_m']<.025
    assert obs[0]['actual_distinct_interwhorl_minor_shoot_count']==0 and all(q['actual_distinct_interwhorl_minor_shoot_count']==0 and q['actual_individual_needle_count']==0 for q in obs if q['age_years']>=19.5)
    return obs
def a_ge(a,b):return a>=b

def derive(base):
    c=exact_authority(base);old,h=exact_native_needle(base,c['master']);T,keys,taper=weighted_source(c);rows,prototypes=twig_plan(c,old);dates=life(rows,prototypes)
    prot=(json.dumps(dict(actual_source_sites=rows,actual_individual_twig_meshes=prototypes),sort_keys=True,separators=(',',':'))+'\n').encode();cache={'juvenile-bole-additive-pose.f32':T,'actual-interwhorl-shoot-meshes.json':prot}
    q=dict(scope='D10 source-only evidence-backed small interwhorl juvenile shoots with true short needle meshes and continuous stem taper; no native or art claim.',source_D9_native_sha256=D9,source_D9_author_sha256=AUTHOR,source_D9_stock_sha256=STOCK,source_D9_root_sha256=ROOT,source_D9_root_lifecycle_sha256=LIFE,source_D9_needle_sha256=NEEDLE,source_D9_f43_actual_RGB_sha256=RGB,source_D9_f43_actual_optic_sha256=c['source_optic_sha'],source_D9_f43_actual_PNG_sha256=c['source_optic_png_sha'],source_D9_f43_archive_receipt_sha256=c['source_optic_archive_receipt_sha'],actual_source_D9_original_24_vertex_needle_prototype_f32_sha256=h,actual_source_unchanged_3110_original_axes_2379_sites_5488_later_sprays_7_D9_roots=True,actual_new_source_short_interwhorl_sites=len(rows),actual_new_source_individual_needles=sum(x['actual_needle_count']for x in rows),actual_all_7_existing_root_sockets_and_first_two_trunk_rings_exact=True,actual_source_new_taper_key_records=keys,actual_taper_lifecycle_observations=taper,actual_new_shoot_phenology_observations=dates,actual_new_surface_sites=rows,actual_source_real_spruce_morphology=[dict(url='https://plants.sc.egov.usda.gov/DocumentLibrary/plantguide/pdf/pg_pipu.pdf',application='USDA: many small twigs on main trunk and between major whorls; use short asymmetrical natural interwhorl shoots, not padded major whorl.'),dict(url='https://plants.ces.ncsu.edu/plants/picea-pungens/',application='NC State: rigid saber-like incurved needles around stems and blunt yellowish brown vegetative buds; no floppy foliage.'),dict(url='https://landscapeplants.oregonstate.edu/plants/picea-pungens',application='Oregon State: needle four-sided, stiff and prickly, adult 2–3 cm; juvenile modeled individually ~11–24mm, retained original D9 length.'),dict(url='https://research.fs.usda.gov/silvics/blue-spruce',application='US Forest Service: young growth slow, symmetry varies natural stands, epicormic branches common; real short minor shoot source, no mature wholesale replacement.')],local_source_cache=[dict(name=n,bytes=len(y),sha256=H(y))for n,y in cache.items()])
    return q,cache
if __name__=='__main__':
    assert len(sys.argv)==2;out=Path(sys.argv[1]);assert not out.exists();q,data=derive(BASE);out.mkdir(mode=0o700)
    for p,b in data.items():
        with (out/p).open('xb')as f:f.write(b)
    with (out/'source-proof.json').open('x')as f:json.dump(q,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps(dict(source_proof_sha256=disk(out/'source-proof.json'),total_new_sites=q['actual_new_source_short_interwhorl_sites'],actual_new_individual_needles=q['actual_new_source_individual_needles'],actual_f43=next(x for x in q['actual_new_shoot_phenology_observations']if x['age_years']==2.8),cache=q['local_source_cache']),indent=1))
