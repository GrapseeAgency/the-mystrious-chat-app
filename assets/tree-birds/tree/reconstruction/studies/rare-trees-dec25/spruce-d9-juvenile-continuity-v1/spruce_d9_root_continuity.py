"""D9 genuine young root-neck continuity from the actual D8 ray diagnosis.

Keep all original seven root axes, socket rings, terrain, ground horizon,
camera, branch and leader geometry untouched. Preserve every original
native shape key. Add local age-weighted root surface corrections on a
bounded run of the existing proximal rings. The corrected root descends
close to the stem, then follows the original irregular distal root below
grade. This addresses visible continuous faces, not just ring vertices.
"""
import sys, json, hashlib, math
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/'spruce-d8-juvenile-anatomy-v1'))
sys.path.insert(1,str(BASE/'spruce-d7-root-continuity-v1'))
import spruce_d8_geometry as D8,d7_root_source as R7
import spruce_d9_needle_direction as N9
CACHE='8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801'
ROOT7='a2471ee6afadc08a8c82ac6ada71f9aa1569afd34d0300fc3034f00432b967cf'
ROOT_RAY='4992fdc2a85dc4d9885c4613ddce0c6253acfcf69cef51f9cf03742b529fe031'
KEYS8='bb10155da87c574f33c732733bfd77470156b927dae7a09d4f82062a8c64f13d'
NEEDLE_PURE='9b92869a9b249594377d40ff341b176625876f98bff3b43e8bf126e0173048da'
FRAMES=(1,43,85,135,170,200,239,241,423,593)
def H(x):return hashlib.sha256(x).hexdigest()
def js(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(x):return np.asarray(x,dtype='<f4').tobytes()
def as_saved(x):return np.asarray(x,dtype='<f4').astype('f8')
def unit(a):
    a=np.asarray(a,dtype='f8');n=float(np.linalg.norm(a));assert n>1e-14;return a/n
def rotation_between(a,b):
    a,b=unit(a),unit(b);v=np.cross(a,b);s=float(np.linalg.norm(v));c=float(np.dot(a,b))
    assert c>-0.98
    if s<1e-10:return np.eye(3)
    x,y,z=v;K=np.array([[0.,-z,y],[z,0.,-x],[-y,x,0.]])
    m=np.eye(3)+K+K@K*((1-c)/(s*s));assert np.max(np.abs(m@m.T-np.eye(3)))<1e-10
    return m
def grade_grid(terrain):
    V,F=terrain['ground'];v=np.asarray(V,'f8');xy=np.unique(v[:,0]);n=len(xy);z=v.reshape(n,n,3)
    assert np.array_equal(z[:,:,0],np.broadcast_to(xy[None,:],(n,n))) and np.array_equal(z[:,:,1],np.broadcast_to(xy[:,None],(n,n)))
    assert len(F)==(n-1)**2 and all(tuple(F[j*(n-1)+i])==(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)for j in range(n-1)for i in range(n-1))
    def grade(p):
        p=np.asarray(p,dtype='f8');x,y=p[...,0],p[...,1];i=np.clip(np.searchsorted(xy,x,'right')-1,0,n-2);j=np.clip(np.searchsorted(xy,y,'right')-1,0,n-2);u=(x-xy[i])/(xy[i+1]-xy[i]);w=(y-xy[j])/(xy[j+1]-xy[j])
        a,b,c,d=z[j,i,2],z[j,i+1,2],z[j+1,i+1,2],z[j+1,i,2]
        h1=np.where(u>=w,a*(1-u)+b*(u-w)+c*w,a*(1-w)+c*u+d*(w-u))
        h2=np.where(u+w<=1,a*(1-u-w)+b*u+d*w,c*(u+w-1)+b*(1-w)+d*(1-u))
        return np.minimum(h1,h2),np.maximum(h1,h2)
    return grade
def old_pose(b,Q,d7,d8,blob,age):
    T=as_saved(Q['thin']);F=as_saved(Q['full']);K=as_saved(d7['new_key']);N=len(T)
    assert H(f32(T))==d8['original_basis_sha256'] and d7['basis_sha256']==H(f32(T))
    old=T+(F-T)*D8.radial_gain(age)+(K-T)*R7.correction(age)
    for j,row in enumerate(d8['keys']):
        p=row['offset_bytes'];n=row['bytes'];raw=blob[p:p+n];assert len(raw)==12*N and H(raw)==row['sha256']
        value=D8.weight(j,age);source=np.frombuffer(raw,'<f4').astype('f8').reshape(-1,3)
        old+=(source-T)*value
    return old
def world_pose(P,b,age,old):
    S=D8.world_scales(P,age);assert b.parent==0
    o=np.asarray(P.xyz(b.id),'f8')*S[0];return old*S[b.id]+o,o,S[b.id]
def repair(P,b,Q,old,age,grade):
    n,k=Q['rings'],Q['sides'];assert len(old)==n*k and k==14
    before,o,s=world_pose(P,b,age,old);assert s>0
    release=(1-D8.smooth((age-4.5)/15.0))*D8.smooth((age-.85)/.55)
    if release==0:return old.copy(),dict(anchor_ring=0,distal_unchanged_from_ring=6,release=0.)
    # Adjacent young roots are genuinely different lengths and directions.
    # A slightly asymmetric bounded transition uses the existing axis ID.
    # No new root geometry, copied canopy or camera edit.
    J=5+((b.id*7+2)%3);assert n>J+1
    original=old.reshape(n,k,3);c=original.mean(1);c2=c.copy()
    for j in range(1,J):
        u=j/J
        # Ease root centerline in close to the original bole, then rejoin
        # the old path exactly, retaining tangent continuity at the join.
        curved=u*D8.smooth(u);x=J*(u+(curved-u)*release);a=min(J-1,int(x));t=x-a
        c2[j]=c[a]*(1-t)+c[a+1]*t
        world=o+s*c2[j];radius=float(np.max(np.linalg.norm(original[j]-c[j],axis=1))*s)
        samples=np.array([world+np.array([i*radius,k0*radius,0.])for i,k0 in ((0,0),(1,0),(-1,0),(0,1),(0,-1))])
        g=float(np.min(grade(samples)[0]))
        # The actual crest follows the uneven original soil; support goes
        # down before extending along the existing distal underground path.
        # Bound the movement in local anatomy so a just-born, tiny root
        # cannot generate huge world or inverse-scale displacements.
        margin=.004+.00075*math.sin(b.id*1.61+j*.71)
        turn=release*(1-D8.smooth((u-.56)/.44))
        drop=min(max(0.,world[2]-(g-radius-margin))*turn,.22*s)
        c2[j,2]-=drop/s
    out=original.copy()
    for j in range(1,J):
        m=rotation_between(c[j+1]-c[j-1],c2[j+1]-c2[j-1])
        out[j]=c2[j]+(original[j]-c[j])@m.T
        # A real rounded section. The original local cross-section radius
        # and every corresponding original point index are maintained.
        q0=np.linalg.norm(original[j]-c[j],axis=1);q1=np.linalg.norm(out[j]-c2[j],axis=1)
        assert np.max(np.abs(q0-q1))<1e-10
    assert np.array_equal(out[0],original[0]) and np.array_equal(out[J:],original[J:])
    # Do not permit folded or zero-length longitudinal centerline spans.
    horiz=unit(np.r_[c[-1,:2]-c[0,:2],0.]);spans=np.diff(c2,axis=0)
    assert np.min(spans[:J]@horiz)>1e-7 and np.min(np.linalg.norm(spans,axis=1))>1e-6
    return out.reshape(-1,3),dict(anchor_ring=0,distal_unchanged_from_ring=J,release=release,actual_minimum_proximal_centerline_span_m=float(np.min(np.linalg.norm(spans[:J],axis=1))*s))
def surfaces(pts,faces,grade):
    # Conservatively sample BOTH quad diagonal triangulations, and fan
    # triangulations of caps. A sole ring-vertex census previously missed
    # .0506m of exposed actual root surface.
    uv={};blocks=[]
    for f in faces:
        seq=[(f[0],f[j],f[j+1])for j in range(1,len(f)-1)]
        if len(f)==4:seq += [(f[1],f[2],f[3]),(f[1],f[3],f[0])]
        for i,j,k in seq:
            a,b,c=pts[[i,j,k]];N=max(5,min(30,int(math.ceil(max(np.linalg.norm(a-b),np.linalg.norm(b-c),np.linalg.norm(c-a))/.004))))
            if N not in uv:uv[N]=np.asarray([(x/N,y/N,(N-x-y)/N)for x in range(N+1)for y in range(N+1-x)],dtype='f8')
            blocks.append(uv[N]@np.array([a,b,c]))
    p=np.concatenate(blocks);z=p[:,2]-grade(p)[0];r=np.linalg.norm(p[:,:2],axis=1)
    return dict(samples=len(p),actual_approximate_continuous_surface_radius_above_grade_m={str(t):float(r[z>=t].max())if np.any(z>=t)else 0. for t in (-.0015,0.,.003,.010)},actual_highest_crest_m=float(z.max()))
def source(base):
    b=Path(base);s=b/'colorado-blue-spruce';d6=s/'revision-d6';manifest=d6/'checks/source-checkpoint.json'
    assert disk(manifest)==N9.D6
    for row in json.loads(manifest.read_bytes())['paths']:
        p=d6/row['path'];assert p.is_file()and not p.is_symlink()and disk(p)==row['sha256']and p.stat().st_size==row['bytes']
    sys.path.insert(0,str(d6/'Source'));from architecture import build
    P=build('spruce');assert len(P.axes)==3110 and [q.id for q in P.axes if q.role=='root']==list(range(32,39))
    master=s/'native-author-guarded-d8/Colorado-Blue-Spruce-Native-D8.blend';old=s/'native-reopen-guarded-d8-import-fixed/native-reopen-base.json';author=master.parent/'author-proof.json';ray=s/'native-d8-f43-root-ray-diagnostic/ray-proof.json'
    expect=s/'d8-native-expectations';d7=s/'native-author-guarded-d7/source-root-proof.json';cache=s/'native-reopen-clean-d5-1-cached-v1/source-expectations.json'
    for p,h in ((master,N9.D8),(old,N9.BASE),(author,N9.AUTHOR),(ray,ROOT_RAY),(expect/'source-proof.json',N9.PROOF),(expect/'juvenile-shape-keys.f32',KEYS8),(d7,ROOT7),(cache,CACHE),(HERE/'direction-source-expected.json',NEEDLE_PURE)):
        assert disk(p)==h
    rd=json.loads(ray.read_bytes());assert rd['native_sha256']==N9.D8 and rd['actual_native_rgb_sha256']==N9.RGB and rd['actual_source_frame_camera_and_master_restored']
    p=rd['actual_all_seven_roots_continuous_sample_statistics'];r=p['actual_exposed_radius_by_height_m']
    assert p['samples']==406276 and abs(r['0.0']-.05063909144102975)<1e-12 and abs(r['0.003']-.04391542887145804)<1e-12
    assert abs(rd['actual_all_seven_roots_vertex_statistics']['actual_exposed_radius_by_height_m']['0.0']-.0029206264018416805)<1e-12
    assert rd['actual_scene_hit_census']=={'Uneven continuous terrain under and beyond real roots':8,'Wood continuous bole · shared annual rings':3,'Wood seamless proximal support 0032':1,'Wood seamless proximal support 0033':3,'Wood seamless proximal support 0034':4}
    assert all(-.012<v['actual_height_above_terrain_m']<-.010 for v in rd['actual_bole_lowest_48_vertices'][:32])
    rays=[x for x in rd['actual_targeted_pixel_ray_rows']if x['actual_scene_nearest_hit']['replacement_support_id']in (32,33,34)]
    assert len(rays)==8 and all(x['actual_scene_nearest_hit']['face_index']<14 for x in rays)
    assert max(x['actual_scene_nearest_hit']['hit']['actual_radius_from_original_base_m']for x in rays)>.05
    Q=json.loads(cache.read_bytes());D7=json.loads(d7.read_bytes())['source_root_new_key_data'];D=json.loads((expect/'source-proof.json').read_bytes());blob=(expect/'juvenile-shape-keys.f32').read_bytes()
    R={q['native_object']:q for q in D['source_actual_additive_key_records']};assert len(Q['blueprint']['rings'])==306 and Q['blueprint']['rings'][0]['p']==[0.,0.,-.035] and len(Q['branches'])==281
    return P,Q,D7,R,blob,rd
def derive(base):
    P,Q,D7,R,blob,actual=source(base);grade=grade_grid(Q['terrain'])
    data=[];rows=[];offset=0;poses={}
    for i in range(32,39):
        b=P.axes[i];q=Q['branches'][str(i)];old=R[f'Wood seamless proximal support {i:04d}'];T=as_saved(q['thin']);k=q['sides'];n=q['rings'];J=5+((i*7+2)%3)
        assert k==14 and len(T)==n*k
        F=q['faces'];assert len(F)==(n-1)*k+2
        patches=[]
        for j,age in enumerate(D8.AGES):
            oldpose=old_pose(b,q,D7[str(i)],old,blob,age)
            new,info=repair(P,b,q,oldpose,age,grade)
            delta=new-oldpose
            assert np.max(np.abs(delta[:k]))<1e-14 and np.max(np.abs(delta[J*k:]))<1e-14
            if age==D8.AGES[-1]:
                assert np.array_equal(new,oldpose);continue
            key=(T+delta).astype('<f4');assert f32(key[:k])==f32(T[:k]) and f32(key[J*k:])==f32(T[J*k:])
            by=key.tobytes();name=f'D9 rooted neck continuity {age:05.2f}'
            patches.append(dict(age=age,index=j,key_name=name,driver_expression=D8.expr(j),offset_bytes=offset,bytes=len(by),sha256=H(by),actual_root_source_curve=info));data.append(by);offset+=len(by)
        rows.append(dict(root_axis=i,native_object=old['native_object'],sides=k,rings=n,original_basis_sha256=H(f32(T)),source_original_D8_key_sha256=[a['sha256']for a in old['keys']],source_original_D7_burial_sha256=D7[str(i)]['new_key_sha256'],source_original_faces_sha256=D7[str(i)]['faces_sha256'],original_first_ring_exact=True,distal_unchanged_from_ring=J,new_key_records=patches))
        poses[i]=(q,old)
    observations=[];D9blob=b''.join(data);assert len(D9blob)==offset
    # Interpolated true age poses, not only exact shape-key knots.
    for age in (.85,1.10,1.35,1.75,2.10,2.45,2.80,3.15,3.75,4.50,6.20,9.50,15.,19.50,34.20):
        oldall=[];newall=[];tips=[];maximum_rise=0.;pose_rows=[]
        for rr in rows:
            i=rr['root_axis'];b=P.axes[i];q,old=poses[i];k=rr['sides'];J=rr['distal_unchanged_from_ring'];T=as_saved(q['thin'])
            a=old_pose(b,q,D7[str(i)],old,blob,age);z=a.copy()
            for j,x in enumerate(rr['new_key_records']):
                by=D9blob[x['offset_bytes']:x['offset_bytes']+x['bytes']];K=np.frombuffer(by,'<f4').astype('f8').reshape(-1,3);z+=(K-T)*D8.weight(j,age)
            assert np.array_equal(a[:k],z[:k])and np.array_equal(a[J*k:],z[J*k:])
            if age>=19.5:assert np.array_equal(a,z)
            aw,o,s=world_pose(P,b,age,a);zw,_,_=world_pose(P,b,age,z)
            so=surfaces(aw,q['faces'],grade);sn=surfaces(zw,q['faces'],grade);oldall.append(so);newall.append(sn)
            tip=float(np.max(zw[-k:,2]-grade(zw[-k:])[0]));tips.append(tip);maximum_rise=max(maximum_rise,sn['actual_highest_crest_m'])
            # The actual first socket ring and entire distal root exactly
            # unchanged means this is a curve through the same tree.
            pose_rows.append(dict(axis=i,source_exact_same_socket_and_distal=True,old_continuous_surface=so,new_continuous_surface=sn,actual_tip_highest_m=tip))
        def reach(obs,x):return max(o['actual_approximate_continuous_surface_radius_above_grade_m'][str(x)]for o in obs)
        obs=dict(age_years=age,old_sampled_exposed_radius_m=reach(oldall,0.),new_sampled_exposed_radius_m=reach(newall,0.),old_sampled_radius_above3mm_m=reach(oldall,.003),new_sampled_radius_above3mm_m=reach(newall,.003),actual_new_distal_tip_highest_m=max(tips),actual_root_highest_shoulder_m=maximum_rise,actual_all_old_mature_shape_exact=age>=19.5,per_root=pose_rows)
        observations.append(obs)
    f43=next(x for x in observations if x['age_years']==2.8)
    assert f43['old_sampled_exposed_radius_m']>.045 and f43['old_sampled_radius_above3mm_m']>.039,(f43['old_sampled_exposed_radius_m'],f43['old_sampled_radius_above3mm_m'])
    assert f43['new_sampled_exposed_radius_m']<.014 and f43['new_sampled_radius_above3mm_m']<.012,(f43['new_sampled_exposed_radius_m'],f43['new_sampled_radius_above3mm_m'])
    assert f43['actual_new_distal_tip_highest_m']<-.08
    assert all(q['actual_new_distal_tip_highest_m']<.006 for q in observations if q['age_years']>=2.8)
    assert all(q['new_sampled_exposed_radius_m']==q['old_sampled_exposed_radius_m'] and q['new_sampled_radius_above3mm_m']==q['old_sampled_radius_above3mm_m'] for q in observations if q['age_years']>=19.5)
    receipt=dict(scope='D9 actual D8 root-ray-derived corrective source. All original D8 geometry/axes/keys, same actual ground and camera retained. Only near-bole root curve via new additive keys. Native and art verification separate.',source_D8_exact_master_sha256=N9.D8,source_D8_author_sha256=N9.AUTHOR,source_D8_actual_stock_sha256=N9.BASE,source_D8_actual_root_ray_sha256=ROOT_RAY,source_D8_original_root_pose_cache_sha256=KEYS8,source_D8_original_shape_proof_sha256=N9.PROOF,source_D7_preserved_root_sha256=ROOT7,source_D51_exact_terrain_and_wood_sha256=CACHE,source_D9_exact_direction_pure_sha256=NEEDLE_PURE,actual_D8_continuous_root_exposed_radius_m=actual['actual_all_seven_roots_continuous_sample_statistics']['actual_exposed_radius_by_height_m']['0.0'],actual_D8_continuous_root_exposed_above3mm_m=actual['actual_all_seven_roots_continuous_sample_statistics']['actual_exposed_radius_by_height_m']['0.003'],actual_old_vertex_only_exposed_radius_m=actual['actual_all_seven_roots_vertex_statistics']['actual_exposed_radius_by_height_m']['0.0'],actual_old_trunk_ring_already_below_real_grade=True,source_original_3110_axes_and_seven_root_parents_exact=True,source_original_first_socket_and_distal_root_exact=True,source_original_all_wood_geometry_and_adult_root_shape_exact=True,source_original_terrain_and_camera_untouched=True,source_new_root_shape_keys=rows,actual_pure_continuous_surface_observations=observations,local_cache=dict(name='root-curve-additive.f32',bytes=len(D9blob),sha256=H(D9blob)))
    return receipt,D9blob
if __name__=='__main__':
    assert len(sys.argv) in (2,3)
    b=Path(sys.argv[1]);q,by=derive(b)
    if len(sys.argv)==3:
        o=Path(sys.argv[2]);assert o==b/'colorado-blue-spruce/d9-root-curve-expectations'and not o.exists();o.mkdir(mode=0o700)
        p=o/q['local_cache']['name']
        with p.open('xb')as f:f.write(by)
        assert disk(p)==q['local_cache']['sha256']
    print(json.dumps(q,sort_keys=True,indent=2))
