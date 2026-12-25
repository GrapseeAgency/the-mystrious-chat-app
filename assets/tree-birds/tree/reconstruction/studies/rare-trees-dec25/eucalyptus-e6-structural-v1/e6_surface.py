"""Rainbow Eucalyptus E6 source-only anatomy and weathered pigment refinement.
Exact E5 parent geometry, 48 original rind offsets, all native clocks/axes,
all canopy and branch support geometry remain the authority. Changes are
only the rooted outer shared cambium crest, free curled edges and local
two-phase blend/weather channels. No files written here; no native.
"""
import hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(q):return np.asarray(q,dtype='<f4').tobytes()
def smooth(q):q=np.clip(q,0,1);return q*q*(3-2*q)
E5_CACHE='c5bf44ec968d6eda1025ce8beecaa9335754597ed9cc00e2e084c50a6b089c49'
E5_PHASE=['34e7a24df9dcea06f5cd0b06d3796ba956dfd66f08a467de453b73468fad69ef','9e84c378a64885e67ce93522f3b644759ebae15e165df3489739b6dcabae64ae']
E5_CLEAN='0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e'
E5_READBACK='927aa80e220e41436c8d9836c9ba1ffa8679e3a51a3eed53adc381552866d83d'
E6_PALETTE=[(0.,(.041,.197,.034,1)),(.10,(.075,.238,.051,1)),(.20,(.158,.219,.069,1)),(.32,(.066,.156,.112,1)),(.43,(.060,.133,.176,1)),(.55,(.120,.078,.127,1)),(.65,(.211,.109,.066,1)),(.77,(.282,.126,.042,1)),(.88,(.179,.064,.040,1)),(.999,(.089,.044,.031,1))]
def grade_fun(V,F):
    V=np.asarray(V,dtype='f8');x=np.unique(V[:,0]);y=np.unique(V[:,1]);n=len(x);assert n*len(y)==len(V)
    Z=V.reshape(len(y),n,3);assert np.all(Z[:,:,0]==x[None,:])and np.all(Z[:,:,1]==y[:,None])
    assert len(F)==(n-1)*(len(y)-1)
    assert all(tuple(F[j*(n-1)+i])==(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i)for j in range(len(y)-1)for i in range(n-1))
    def grade(a,b):
        i=max(0,min(n-2,int(np.searchsorted(x,a,'right')-1)));j=max(0,min(len(y)-2,int(np.searchsorted(y,b,'right')-1)))
        u=(a-x[i])/(x[i+1]-x[i]);v=(b-y[j])/(y[j+1]-y[j])
        z0,z1,z2,z3=Z[j,i,2],Z[j,i+1,2],Z[j+1,i+1,2],Z[j+1,i,2]
        a0=z0*(1-u)+z1*(u-v)+z2*v if u>=v else z0*(1-v)+z2*u+z3*(v-u)
        b0=z0*(1-u-v)+z1*u+z3*v if u+v<=1 else z2*(u+v-1)+z1*(1-v)+z3*(1-u)
        return float(min(a0,b0))
    return grade
def roots(B,grade):
    old=np.asarray(B['root_full'],'f8');new=old.copy();loops=B['root_new_loops'];outer=B['root_outer_ring'];base=B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices'];n=len(loops);assert len(base)==len(outer)==64 and n==22
    C=old[base].mean(0);r0=np.linalg.norm(old[base,:2]-C[:2],axis=1);r1=np.linalg.norm(old[outer,:2]-C[:2],axis=1);reach=r1-r0;assert reach.max()>.20
    # Use actual existing root radial lobes rather than invent new directions.
    # Round narrow crests within the same x/y footprint; inter-root valleys
    # sink sooner into the actual loam. Existing original outer rim unchanged.
    strength=np.clip(reach/reach.max(),0,1);obs=[];old_vis=[];new_vis=[]
    for j,ids in enumerate(loops):
        u=(j+1)/n;oldh=[];newh=[]
        for k,i in enumerate(ids):
            x,y,z=old[i];soil=grade(x,y);g=float(strength[k]);a=math.atan2(y-C[1],x-C[0])
            variation=.84+.16*math.sin(3*a+1.28*math.sin(5*a))
            lift=(.14*g**2*variation-.070*(1-g)**1.8)*math.sin(math.pi*u)**1.7
            embed=.092*smooth((u-.39)/.34)
            weight=float(smooth(u/.16)*(1-smooth((u-.84)/.16)))
            dz=weight*(lift-embed);new[i,2]=z+dz
            oldh.append(float(z-soil));newh.append(float(new[i,2]-soil))
            if oldh[-1]>.006:old_vis.append(float(math.hypot(x-C[0],y-C[1])))
            if newh[-1]>.006:new_vis.append(float(math.hypot(x-C[0],y-C[1])))
        obs.append(dict(loop=j,old_above_grade_fraction=float(np.mean(np.asarray(oldh)>0)),new_above_grade_fraction=float(np.mean(np.asarray(newh)>0)),old_max_shoulder_m=max(oldh),new_max_shoulder_m=max(newh)))
    # Exact upper original trunk shape, old XY, original shared ring,
    # pre-growth thin+full pose and buried outer root rim all untouched.
    changed={i for row in loops[:-1]for i in row};unchanged=sorted(set(range(len(old)))-changed)
    assert f32(old[unchanged])==f32(new[unchanged])and f32(old[:,:2])==f32(new[:,:2])
    assert f32(new[base])==f32(old[base])and f32(new[outer])==f32(old[outer])
    assert max(new[i,2]-grade(*new[i,:2])for i in outer)<-.0349
    assert len(changed)==21*64
    proof=dict(original_shared_bole_ring=3,original_shared_bole_indices=base,all_original_upper_bole_shape_key_positions_unchanged=True,all_previous_root_XY_coordinates_unchanged=True,original_buried_outer_ring_all_positions_exact=True,actual_changed_root_crest_vertices=int(np.sum(np.any(new!=old,axis=1))),new_root_full_sha256=H(f32(new)),old_root_full_sha256=H(f32(old)),actual_old_visible_reach_m=max(old_vis),actual_new_visible_reach_m=max(new_vis),old_root_max_visible_height_m=max(v['old_max_shoulder_m']for v in obs),new_root_max_visible_height_m=max(v['new_max_shoulder_m']for v in obs),actual_root_crest_profiles=obs,actual_original_outer_root_tip_above_grade_m=max(new[i,2]-grade(*new[i,:2])for i in outer))
    return new,proof
def peels(B):
    curls=[];roles=[];proof=[]
    for i,r in enumerate(B['ribbons']):
        thin=np.asarray(r['thin'],'f8');full=np.asarray(r['full'],'f8');old=np.asarray(r['curl'],'f8');lip=np.asarray(r['lip'],'f8');n=len(full);M=n//2;assert n==902 and M==41*11
        new=old.copy();delta=np.zeros((M,3))
        for j in range(M):
            u=(j//11)/40.;x=lip[M+j];g=float(smooth((x-.12)/.72))
            # Same actual hairline attached inner tissue; only free lip bends
            # further in irregular shallow rolls, both physical layers together.
            gain=1.+g*(.18+.37*(.5+.5*math.sin(2*math.pi*3.27*u+i*.73)))*(.70+.30*math.sin(2*math.pi*u+i*.17)**2)
            delta[j]=(old[M+j]-full[M+j])*(gain-1.)
            new[j]+=delta[j];new[M+j]+=delta[j]
        core=lip<=.12;assert f32(new[core])==f32(old[core])
        assert np.max(np.abs((new[M:]-new[:M])-(old[M:]-old[:M])))<1e-10
        f=r['faces'];role=[1 if all(q<M for q in z) else 0 if all(q>=M for q in z) else 2 for z in f];assert role.count(0)==role.count(1)==400 and role.count(2)==100
        oldlift=np.linalg.norm(old-full,axis=1);newlift=np.linalg.norm(new-full,axis=1);assert newlift.max()>oldlift.max() and np.max(np.linalg.norm(delta,axis=1))<.017
        curls.append(new);roles.append(role);proof.append(dict(patch_id=r['patch_id'],original_strip_phase_offset_days=r['phase']*365.,actual_core_vertices=int(core.sum()),old_outer_lift_max_m=float(oldlift.max()),new_outer_lift_max_m=float(newlift.max()),max_additional_free_lip_shift_m=float(np.max(np.linalg.norm(delta,axis=1))),actual_thickness_vectors_exact=True,actual_original_thin_key_sha256=H(f32(thin)),actual_original_attached_full_key_sha256=H(f32(full)),actual_original_curl_key_sha256=H(f32(old)),actual_new_curl_key_sha256=H(f32(new)),actual_face_role_counts=[role.count(k)for k in (0,1,2)]))
    assert len(curls)==48
    return curls,roles,proof
def pigment(cache,B):
    old=[]
    for n,h in zip(('phase-primary.raw','phase-neighbor.raw'),E5_PHASE):
        f=cache.parent/n;assert disk(f)==h and f.stat().st_size==9437184
        old.append(np.frombuffer(f.read_bytes(),np.uint8).reshape(3072,768,4))
    A,Bb=old;X=A.copy();Y=Bb.copy()
    z=A[:,:,2].astype('f8')/255.;weather=Bb[:,:,2].astype('f8')/255.
    # Edge-aware transition width only, original exposed age sin/cos fields
    # stay exact; no full-field pastel mixing. Real boundary weather halo.
    x=2*z-1;feather=.5+.5*np.sign(x)*np.abs(x)**1.34
    halo=4*z*(1-z)
    length=float(B['rings'][-1]['s']);assert 26.<length<32.;s=(np.arange(3072,dtype='f8')[:,None]+.5)*length/3072;t=(np.arange(768,dtype='f8')[None,:]+.5)*2*math.pi/768
    grain=(np.sin(61*t+47*s)*np.sin(23*t-31*s)+.52*np.sin(143*t+82*s+.7*np.sin(19*t-3*s)))/1.52
    # Irregular centimeter-scale dry/powdery margin, not a printed grid:
    # damp the contribution in fully coherent physical sheet cores.
    feather=np.clip(feather+.046*halo*grain,0,1)
    newweather=np.clip(weather+.16*halo+.085*(.25+.75*halo)*grain,0,.87)
    X[:,:,2]=np.rint(255*feather).astype(np.uint8);Y[:,:,2]=np.rint(255*newweather).astype(np.uint8)
    for a,b in ((A,X),(Bb,Y)):assert np.array_equal(a[:,:,:2],b[:,:,:2])and np.array_equal(a[:,:,3],b[:,:,3])
    f=lambda a:float(np.mean((a>.16)&(a<.84)))
    newf=f(X[:,:,2].astype('f8')/255.)
    assert .24<newf<.42 and newf>f(z)
    # Preserve strong species-specific pigment contrasts; E6 never returns to
    # E4 half-frame powder pastel. Phase stays exact on both physical layers.
    green=np.asarray(E6_PALETTE[1][1][:3]);blue=np.asarray(E6_PALETTE[4][1][:3]);rust=np.asarray(E6_PALETTE[7][1][:3]);assert green[1]>green[0]*2 and blue[2]>blue[0]*2 and rust[0]>rust[2]*5
    proof=dict(old_primary_sha256=E5_PHASE[0],old_neighbor_sha256=E5_PHASE[1],new_primary_sha256=H(X.tobytes()),new_neighbor_sha256=H(Y.tobytes()),original_two_local_phase_fields_and_alpha_exact=True,old_transition_fraction=f(z),new_transition_fraction=newf,actual_new_weather_mean=float(np.mean(Y[:,:,2])/255.),actual_local_color_palette=E6_PALETTE,physical_exposure_clocks_and_sheet_ids_unchanged=True,metric_micro_margin_field=True)
    return X,Y,proof
def derive(cache):
    cache=Path(cache);assert disk(cache)==E5_CACHE
    q=json.loads(cache.read_bytes());B=q['blueprint'];terrain=q['terrain'];grade=grade_fun(*terrain['ground']);root,rproof=roots(B,grade);curl,role,cproof=peels(B);A0,A1,p=pigment(cache,B)
    proof=dict(scope='E6 actual source derivation from exact E5 geometry/cache. No native or artistic claim.',source_E5_master_sha256=E5_CLEAN,source_E5_cache_sha256=E5_CACHE,source_E5_native_reopen_sha256=E5_READBACK,original_source_branch_count=len(q['branches']),same_original_122_branch_geometry=True,same_original_48_ribbon_attachment_and_phase_ids=True,root=rproof,peels=cproof,pigment=p)
    return q,grade,root,curl,role,A0,A1,proof
if __name__=='__main__':
    import sys
    assert len(sys.argv)==2;print(json.dumps(derive(Path(sys.argv[1]))[-1],sort_keys=True,indent=2))
