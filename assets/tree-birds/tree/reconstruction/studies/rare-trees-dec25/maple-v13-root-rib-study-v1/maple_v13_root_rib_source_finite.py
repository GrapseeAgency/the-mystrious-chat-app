"""Maple next root-only rib study from exact existing V11 actual f366 source.
Stored native geometry/real matched pixels only; not a native evaluated image.
A future V12/V13 native author must bind actual V11 root/fork ray receipt and
exact underlying same wood. No branch/camera/leaf/old source changes here.
"""
import sys,json,hashlib,math,runpy,collections,struct,importlib.util,ast
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
V11='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54';STOCK='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20';AUTH='2b30c23e417a2071992e873be0720af569b0f9190e6bed851aaefa9717092c8c';PURE='33a004036924bdab8d4412461e29b8b343d0976b48c742fad0dd52f8f750daf0';EXP='6b8be9fa7b2db58f340452dc22210401335da695220f564d8de6505d144deebb';PNG='f1394c7a3b084161b785d1dbed6e014e2e3bb12f5a3d6c62cb5f615b51c05a36';ARCH='efcc102ac7e02d0f18aa701a8ae613c8302023c72396c8a69c823445172592b0';RGB='67a756614a02e30d99fc883876a7e1fe4434278dd4a56920f3d11b5913579f90';PARSE='9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f';HELPER='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d';DIA='cbc90ddb8ec8d442356bacc910fb3092d754246d37c6301fafa2d7a8651fe1d8'
def hashb(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(z):return json.dumps(z,sort_keys=True,separators=(',',':')).encode()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def load(p):
    spec=importlib.util.spec_from_file_location('actual_source_parser',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def grade_grid(V,F):
    V=np.asarray(V,'f8');x=np.unique(V[:,0]);y=np.unique(V[:,1]);n=len(x);G=V.reshape(len(y),n,3)
    assert np.array_equal(G[:,:,0],np.broadcast_to(x[None,:],(len(y),n)))and np.array_equal(G[:,:,1],np.broadcast_to(y[:,None],(len(y),n)))
    assert all(tuple(f)==(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)for j in range(len(y)-1)for i in range(n-1)for f in (F[j*(n-1)+i],))
    def grade(p):
        p=np.asarray(p,'f8');a,b=p[...,0],p[...,1];i=np.clip(np.searchsorted(x,a,'right')-1,0,n-2);j=np.clip(np.searchsorted(y,b,'right')-1,0,len(y)-2);u=(a-x[i])/(x[i+1]-x[i]);v=(b-y[j])/(y[j+1]-y[j]);z0,z1,z2,z3=G[j,i,2],G[j,i+1,2],G[j+1,i+1,2],G[j+1,i,2]
        h0=np.where(u>=v,z0*(1-u)+z1*(u-v)+z2*v,z0*(1-v)+z2*u+z3*(v-u));h1=np.where(u+v<=1,z0*(1-u-v)+z1*u+z3*v,z2*(u+v-1)+z1*(1-v)+z3*(1-u));return np.minimum(h0,h1)
    return grade

def read_source(base):
    old=base/'japanese-maple/native-author-guarded-structural-v11';master=old/'Japanese-Maple-Structural-V11.blend';assert disk(master)==V11 and master.stat().st_size==37043638 and disk(old/'author-proof.json')==AUTH and disk(old/'reopen-proof.json')==STOCK
    prior=json.loads((old/'reopen-proof.json').read_bytes());assert prior['independent_reopen']and prior['native_sha256']==V11
    op=base/'japanese-maple/native-structural-scout-v11-root-profile-fixed/root-adult-matched-v11-root-profile-fixed';exp=op/'native-exposures.jsonl';png=op/'root-adult-matched-v11-root-profile-fixed-f0366.png';arch=op/'safe-archive/archive-receipt.json';assert [disk(x)for x in (exp,png,arch)]==[EXP,PNG,ARCH]and json.loads(arch.read_bytes())['native_pixel_sha256']==RGB
    ex=[json.loads(x)for x in exp.read_text().splitlines()];cam=ex[1]['camera_snapshot'];assert ex[1]['exact_expected_camera']and ex[2]['source_frame']==366 and ex[2]['native_proof']['actual_pre_post_camera_equal']and ex[-1]['complete']
    parser=base/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';helper=base/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(parser)==PARSE and disk(helper)==HELPER;P12=load(parser);R=P12.Reader(master,helper)
    o=R.obj('OBMaple V11 · organic living fork and roots');m,counts=R.mesh(o);nv,ne,nf,nl=counts;assert (nv,ne,nf)==(53505,99797,49971)
    la=R.one(R.ptr(m[-2]+1008),'CustomDataLayer');assert R.raw[la[-2]+32:la[-2]+100].split(b'\0',1)[0]==b'.corner_vert';co=np.frombuffer(R.data(R.ptr(la[-2]+104),nl*4),'<u4');off=np.frombuffer(R.data(R.ptr(m[-2]+256),4*(nf+1)),'<u4');F=[tuple(map(int,co[a:b]))for a,b in zip(off[:-1],off[1:])];assert hashb(js(F))==prior['actual_native_readback']['actual_new_topology_sha256']
    K,poses=R.mesh_poses(m,nv);assert len(poses)==15;h=hashlib.sha256()
    for name,vals in poses.items():h.update(name.encode());h.update(vals.tobytes())
    assert h.hexdigest()==prior['actual_native_readback']['actual_new_pose_sha256'];cache=base/'japanese-maple/v11-native-expectations';q=json.loads((cache/'source-proof.json').read_bytes());assert disk(cache/'source-proof.json')==PURE and b''.join(a.tobytes()for a in poses.values())==(cache/'wood-poses.f32').read_bytes()
    v7=base/'japanese-maple-structural-v7/author_structural_maple.py';F7=runpy.run_path(str(base/'japanese-maple-structural-v8-1/maple_v8_forensic.py'),run_name='maple_v7_exact_source');d,anc,L,V,terrain,tf,_,_,api=F7['load'](base/'japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend',base/'japanese-maple/maple-native-author-input.json',helper,v7)
    for path in ('japanese-maple-structural-v9','japanese-maple-structural-v10','japanese-maple-structural-v11'):sys.path.insert(0,str(base/path))
    import maple_v9_skin as skin,maple_v10_geometry as G10,maple_v11_geometry as G11,maple_v10_forensic as Ray
    P=skin.build_plan(L,d['stems'],anc,d['stations'],V[-1][1],api['directions'](d));P=G11.topology(G10.topology(P,L,skin),skin);assert P['faces']==F and P['vertex_count']==nv
    grade=grade_grid(terrain,tf);actual=skin.grade_function(terrain,tf);assert all(abs(float(grade((x,y)))-actual(x,y))<1e-12 for x,y in ((0,0),(.1,.1),(.3,-.1),(-.2,.3)))
    path=base/'maple-v11-root-fork-anatomy-diagnostic-v1/maple_v11_root_fork_anatomy_diagnostic.py';assert disk(path)==DIA;tree=ast.parse(path.read_text());px=next(ast.literal_eval(x.value)for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='PIX'for t in x.targets));assert len(px)==32
    return dict(P=P,F=F,poses=poses,L=L,skin=skin,G11=G11,Ray=Ray,grade=grade,cam=cam,actual_pixel_rows=px,original_pose_sha=h.hexdigest())

def smooth(x):x=np.clip(x,0.,1.);return x*x*(3-2*x)
def root_candidate(c,V,frame):
    r=c['P']['root'];g=c['grade'];skin=c['skin'];B=V[r['base']];C=B.mean(0);R=skin.rad(B);out=V.copy();outer=V[r['loops'][-1]];bottom=V[r['bottom']];grown=float(skin.smooth((frame-26)/322.));bs=np.asarray([skin.at_weights(V,skin.interp_weights(r['base'],64,k))for k in range(64)])
    # The real dormant Basis collapses all root rings. Keep its exact source
    # and avoid interpreting undefined polar widths before actual growth.
    if grown==0. or R<1e-8:return V.astype('<f4')
    h0=bs[:,2]-g(bs);end=outer[:,2]-g(outer)
    for j,loop in enumerate(r['loops'][:-1]):
        u=(j+1)/r['rows'];p=V[loop];xy=p[:,:2];radial=np.linalg.norm(xy-C[:2],axis=1);theta=np.arctan2(xy[:,1]-C[1],xy[:,0]-C[0]);soil=g(p);blend=.94*grown*float(smooth(u/.17))*(1-float(smooth((u-.72)/.28)))
        # Rounded, laterally distinct cambial ribs. The intervening valley
        # dips into real soil; a smooth convex cross-section replaces the
        # previous broad shallow triangular skirt. The existing donor root
        # directions, underground reach, true shared bole rim and XY all stay.
        minor_drop=max(.002,.065*R);valley=h0*(1-smooth(u/.23))-minor_drop*smooth(u/.23)
        vals=[]
        for i,(a,length) in enumerate(r['directions']):
            a+=.07*math.sin(2.7*u+i*1.63)*u;arc=radial*np.asarray([skin.wrap(t-a)for t in theta]);strength=.84+.16*length/.045
            # Biological asymmetry from the five actual donor root reaches.
            tip=.47+.11*length/.045;crest=max(.007 if R>.07 else .0009,float(np.max(h0)))*strength*(1-smooth(u/tip))-.006*min(1.,R/.12)*smooth(u/tip)
            width=max(1e-8,R*(.31-.12*u)*(.82+.18*length/.045));profile=np.exp(-(arc/width)**2)
            vals.append(valley+(np.maximum(valley,crest)-valley)*profile)
        relative=np.max(vals,axis=0);height=soil+relative
        # Preserve original sealed soil-facing bottom and a positive root
        # shell thickness. No inversion through the underlying original fan.
        ratio=np.clip(radial/np.maximum(1e-12,np.linalg.norm(outer[:,:2]-C[:2],axis=1)),0.,1.);floor=float(bottom[2])*(1-ratio)+outer[:,2]*ratio;minsurface=np.minimum(p[:,2],floor+np.minimum(np.maximum(0.,p[:,2]-floor),np.maximum(.001,.07*R*(1-ratio))))
        out[loop,2]=np.maximum(p[:,2]*(1-blend)+height*blend,minsurface)
    assert np.isfinite(out).all();assert f32(out[:51512])==f32(V[:51512]) and f32(out[r['base']])==f32(B)and f32(out[r['loops'][-1]])==f32(outer)and f32(out[r['bottom']])==f32(bottom)and f32(out[:,:2])==f32(V[:,:2]);ids={x for row in r['loops'][:-1]for x in row};assert all(x in ids for x in np.flatnonzero(out[:,2]!=V[:,2]));return out.astype('<f4')

def surface_metrics(c,V):
    r=c['P']['root'];C=V[r['base']].mean(0);rootids=set(sum(r['loops'],[]));faces=[f for f in c['F']if set(f)<=rootids|set(r['base']) and set(f)&rootids];tri=np.asarray([(f[0],f[j],f[j+1])for f in faces for j in range(1,len(f)-1)],dtype='i4');X=V[tri].astype('f8');area=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1)/2;assert np.all(area>1e-16)
    bary=np.array([(i/8,j/8,1-(i+j)/8)for i in range(9)for j in range(9-i)],'f8');pts=np.einsum('nc,tcd->tnd',bary,X);height=pts[:,:,2]-c['grade'](pts);rad=np.linalg.norm(pts[:,:,:2]-C[:2],axis=2);out=[]
    for threshold in (0.,.003,.005,.010,.020):
        m=height>threshold;outside=m&(rad>.22);out.append(dict(height_m=threshold,actual_approx_continuous_visible_area_m2=float(np.sum(area*m.mean(1))),actual_approx_visible_area_outside_22cm_m2=float(np.sum(area*outside.mean(1))),actual_farthest_visible_surface_m=float(np.max(rad[m],initial=0.)),source_approx_mapped_surface_samples=int(m.sum())))
    rows=[]
    for j,loop in enumerate(r['loops']):
        p=V[loop];hh=p[:,2]-c['grade'](p);rad2=np.linalg.norm(p[:,:2]-C[:2],axis=1);theta=np.arctan2(p[:,1]-C[1],p[:,0]-C[0]);per=[]
        for i,(a,length) in enumerate(r['directions']):
            a+=.07*math.sin(2.7*((j+1)/r['rows'])+i*1.63)*((j+1)/r['rows']);gap=np.asarray([c['skin'].wrap(t-a)for t in theta]);near=np.abs(gap)<.37;crest=float(np.max(hh[near],initial=-1.));lengths=[]
            for k in range(64):
                l=(k+1)%64;h1,h2=hh[k],hh[l];s1,s2=abs(gap[k]),abs(gap[l]);
                if min(s1,s2)>.37:continue
                width=float(np.linalg.norm(p[k,:2]-p[l,:2]));fraction=1. if h1>0 and h2>0 else 0. if h1<=0 and h2<=0 else max(h1,h2)/(abs(h1)+abs(h2));lengths.append(width*fraction)
            w=sum(lengths);per.append(dict(root=i,actual_crest_above_grade_m=crest,actual_approx_above_grade_arc_width_m=w,actual_positive_crest_to_width=crest/w if crest>0 and w>0 else 0.))
        rows.append(dict(loop=j,actual_slope_profile_m=[float(hh.min()),float(hh.max())],actual_crest_and_arc_width_per_original_root=per))
    return dict(continuous_surface=out,actual_root_loop_transverse_profiles=rows,actual_max_root_crest_m=float(max(x['actual_slope_profile_m'][1]for x in rows)),actual_max_original_buried_tip_m=float(rows[-1]['actual_slope_profile_m'][1]),source_continuous_triangle_count=len(tri),source_continuous_sample_count=int(np.prod(height.shape)))

def derive(base):
    c=read_source(base);V=c['poses']['Authored pose 366'].astype('f8');r=c['P']['root'];X=root_candidate(c,V,366);s0=surface_metrics(c,V);s1=surface_metrics(c,X)
    assert s1['actual_max_root_crest_m']>.055 and s1['actual_max_original_buried_tip_m']==s0['actual_max_original_buried_tip_m']
    # True exposed continuous surface, not just lower vertex count; require
    # meaningful reduction of distant low flat tab surface, still raised/
    # rooted proximal shoulder. This is a source candidate, not optics.
    a0=s0['continuous_surface'][0];a1=s1['continuous_surface'][0];assert a1['actual_approx_visible_area_outside_22cm_m2']<a0['actual_approx_visible_area_outside_22cm_m2']*.90
    pixels=[dict(label=label+'-'+str(i),pixel=[x,y],actual_png_rgb=rgb)for i,(label,x,y,rgb)in enumerate(c['actual_pixel_rows'])];rays0=c['Ray'].projected_rays(V,c['F'],c['cam'],{'actual_pixels':pixels});rays1=c['Ray'].projected_rays(X.astype('f8'),c['F'],c['cam'],{'actual_pixels':pixels})
    roots=set(sum(r['loops'],[]));fork=set(sum(c['P']['V11_new_fork_rings'][1:-1],[]));rays=[]
    for a,b,p in zip(rays0,rays1,pixels):
        def label(q):
            if not q['hits']:return 'misses stored wood (not actual native scene background proof)'
            r=set(q['hits'][0]['face_indices']);return 'generated root'if r&roots else 'V11 generated upper fork'if r&fork else 'other original or prior source wood'
        rays.append(dict(pixel=p,stored_V11_old_wood_ray_class=label(a),stored_V13_candidate_wood_ray_class=label(b),stored_V11_old_source_wood_hits=a['hits'],stored_V13_candidate_source_wood_hits=b['hits']))
    # Entire previous nonroot surface, upper fork and all original donor
    # geometry, new V12 organ mounts, exact old camera and grass unaffected.
    blob=[];obs=[]
    for name,v in c['poses'].items():
        frame=1 if name=='Basis'else int(name.split()[-1]);n=root_candidate(c,v.astype('f8'),frame);assert np.isfinite(n).all() and f32(n[:51512])==v[:51512].tobytes()and f32(n[r['loops'][-1]])==v[r['loops'][-1]].tobytes();assert f32(n[sum(c['P']['V11_new_fork_rings'][1:-1],[])])==f32(v[sum(c['P']['V11_new_fork_rings'][1:-1],[])])
        h=n[sum(r['loops'],[]),2]-c['grade'](n[sum(r['loops'],[])]);assert float(np.max(h[-64:]))<.004
        blob.append(n.tobytes());obs.append(dict(shape_key=name,frame=frame,actual_V11_exact_sha256=hashb(v.tobytes()),actual_root_rib_shape_sha256=hashb(n.tobytes()),actual_original_51512_donor_all_prior_forks_and_buried_root_endpoints_same=True,actual_max_root_crest_m=float(np.max(h)),actual_root_tip_above_grade_m=float(np.max(h[-64:]))))
    bb=b''.join(blob);q=dict(scope='Pure source candidate only. V11 actual same-lens PNG demonstrates shallow exposed triangular root tabs. Exact stored SDNA topology/poses and same projection reveal source geometry; real evaluated V11 native root/fork rays mandatory before future native author. No root/branch optical acceptance.',source_V11_sha256=V11,source_V11_stock_sha256=STOCK,source_V11_actual_PNG_sha256=PNG,source_V11_actual_native_RGB=RGB,source_V11_exact_old_pose_sha256=c['original_pose_sha'],actual_same_existing_source_53505_vertices_49971_faces=True,actual_only_generated_root_interior_Z_changes=True,actual_source_root_current_surface=s0,actual_source_root_rounded_candidate_surface=s1,actual_same_matched_projection_stored_source_ray_rows=rays,actual_all_15_source_pose_rows=obs,actual_native_root_and_fork_diagnostic_still_required=True,real_botanical_root_bole_evidence=[dict(url='https://extension.umn.edu/news/planting-future-why-technique-matters-trees',application='Visible swollen root flare at trunk base, natural emergence into soil; retain raised shared cambium and genuine buried endpoints.'),dict(url='https://plants.ces.ncsu.edu/plants/acer-palmatum/',application='Acer palmatum low spreading and varied single/multi-stem shape; no generic inflated exposed radial root sculpture.')],local_source_cache=dict(name='root-only-pose-study.f32',bytes=len(bb),sha256=hashb(bb)))
    return q,bb
if __name__=='__main__':
    assert len(sys.argv)==2;o=Path(sys.argv[1]);assert not o.exists();q,b=derive(BASE);o.mkdir(mode=0o700)
    with (o/q['local_source_cache']['name']).open('xb')as f:f.write(b)
    with (o/'source-proof.json').open('x')as f:json.dump(q,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(dict(source_proof_sha256=disk(o/'source-proof.json'),old_surface=q['actual_source_root_current_surface']['continuous_surface'][0],candidate_surface=q['actual_source_root_rounded_candidate_surface']['continuous_surface'][0],cache=q['local_source_cache']),indent=1))
