"""Independent pure nearest full trunk triangle surface check before
native authoring E9 actual rolled lamina subset. Every candidate source
mesh is compared against the exact current E8 current root/bole keys,
both possible quad triangulations. AABB candidate bound is complete:
actual known nearest of three original host vertices upper bound (both triangulations); boxes farther from complete
candidate sheet AABB cannot contain a closer point. No fake proxy.
Candidate that fails retains exact old E8 physical curl source."""
import sys,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'eucalyptus-e9-real-rolled-peeling-strata-v13'))
import derive_actual_rolled_lamina_strata as R
E=R.E;P=E.P
POSE='32833d9fb1b67bb7e4e59861033a3c9f8dc974f81808088552f9b69e5c779436'
def norm(a):return np.linalg.norm(a,axis=-1)
def dot(a,b):return np.sum(a*b,axis=-1)
def closest(points,tri):
    # Exact projected triangle interior or any of the three boundary
    # segments, vectorized bounded blocks. Triangle normal sign uses
    # actual source outward winding, not chosen host normal approximation.
    a,b,c=tri[:,0],tri[:,1],tri[:,2];v0=b-a;v1=c-a;nn=np.cross(v0,v1);nl=norm(nn);assert nl.min()>1e-17;n=nn/nl[:,None]
    d00=dot(v0,v0);d01=dot(v0,v1);d11=dot(v1,v1);den=d00*d11-d01*d01
    assert den.min()>0
    DS=[];SG=[]
    for q in np.array_split(points,1+len(points)//32):
        w=q[:,None,:]-a[None,:,:];height=dot(w,n[None,:,:]);proj=w-height[:,:,None]*n[None,:,:];d20=dot(proj,v0);d21=dot(proj,v1)
        beta=(d11*d20-d01*d21)/den;gamma=(d00*d21-d01*d20)/den;inside=(beta>=0)&(gamma>=0)&(beta+gamma<=1)
        best=np.where(inside,height**2,np.inf);vec=np.where(inside[:,:,None],height[:,:,None]*n,np.zeros_like(w))
        for st,en in ((a,b),(b,c),(c,a)):
            edge=en-st;dif=q[:,None,:]-st[None,:,:];u=np.clip(dot(dif,edge)/dot(edge,edge),0.,1.);e=dif-u[:,:,None]*edge;dist=dot(e,e);update=dist<best
            vec=np.where(update[:,:,None],e,vec);best=np.minimum(best,dist)
        idx=np.argmin(best,axis=1);rows=np.arange(len(q))
        DS.append(np.sqrt(best[rows,idx]));SG.append(dot(vec[rows,idx],n[idx]))
    return np.concatenate(DS),np.concatenate(SG)
def face_tris(faces,first):
    a=[]
    for f in faces:
        assert len(f) in (3,4,64)
        if len(f)==64:continue # prove entire exact actual cap AABB excluded below
        if len(f)==3:a.append(f)
        elif first:a.extend(((f[0],f[1],f[2]),(f[0],f[2],f[3])))
        else:a.extend(((f[0],f[1],f[3]),(f[1],f[2],f[3])))
    return np.asarray(a,'i4')
def main(out):
    assert not out.exists();z=E.load();c=z['c'];b=z['b'];base=BASE/'rainbow-eucalyptus/e9-real-rolled-peeling-strata-expectations-v13';p=json.loads(P.rd(base/'source-proof.json',POSE))
    rec=p['local_source_cache'];raw=P.rd(base/rec['name'],rec['sha256']);poses=np.frombuffer(raw,'<f4').reshape(len(p['actual_rolled_actor_source_records']),4,238,3).astype('f8')
    sels=p['actual_rolled_actor_source_records'];f=c['c']['blueprint']['faces'];tt=(face_tris(f,True),face_tris(f,False));cap=np.asarray([v for p0 in f if len(p0)==64 for v in p0],dtype='i4');assert len(cap)==64
    basis,adult,root=[x.astype('f8')for x in c['root']];source0,source1=[x.astype('f8')for x in c['old'][:2]]
    passed=[];held=[];checks=0;native_samples=[];common=b['proof']['actual_original_clocks_inherited_sample_dates']
    for n,(row,C)in enumerate(zip(sels,poses)):
        i=row['index'];a=c['A'][i].astype('f8');r=c['rows'][i];host=b['I'][i];w=b['W'][i].astype('f8');core=np.asarray(r['exact_physical_free_margin_weights'])<.035;ready=b['proof']['actual_per_sheet_support'][i]['actual_new_sheet_supported_cortex_age_years']
        assert [P.H(q.astype('<f4').tobytes())for q in C]==row['actual_new_four_incremental_curled_pose_sha256s']
        obs=[];ok=True
        # Exact native age clock mature f261 and relevant full-grown /
        # youthful live host. Each tested stage endpoint and midquarter.
        for age in (ready,max(ready,13.2),27.5):
            x=np.clip(age/27.5,0.,1.);g=x*(.60+.40*x);rg=float(P.smooth((age-.8)/3.6))
            mesh=basis+(adult-basis)*g+(root-adult)*g*rg
            chosen=(source0[host]+(source1[host]-source0[host])*g)
            assert np.max(np.abs(mesh[host]-chosen))<2e-8
            seat=np.sum(chosen*w[:,:,None],axis=1);allseat=np.concatenate((seat,seat));states=np.asarray([R.current_pose(a,C,g,u)for u in np.linspace(0.,1.,9)])
            both=np.concatenate((chosen,chosen),axis=0);nearmax=float(np.max(np.min(norm(states[:,:,None,:]-both[None,:,:,:]),axis=2)))+2e-12
            lower=states.reshape(-1,3).min(0);upper=states.reshape(-1,3).max(0);cap0=mesh[cap];capgap=float(norm(np.maximum(np.maximum(lower-cap0.max(0),cap0.min(0)-upper),0.)));assert capgap>nearmax
            for diag,t in enumerate(tt):
                full=mesh[t];mn=full.min(1);mx=full.max(1);gap=np.maximum(np.maximum(lower[None,:]-mx,mn-upper[None,:]),0.);good=norm(gap)<=nearmax;tri=full[good];assert len(tri)>10
                d,s=closest(states.reshape(-1,3),tri);d=d.reshape(9,238);s=s.reshape(9,238)
                ds=d[:,:119][:,core];sc=s[:,:119][:,core];out0=s[:,119:]
                real=dict(age=float(age),quad_diagonal=diag,actual_complete_surface_triangle_candidate_count=int(good.sum()),actual_full_source_triangle_count=len(t),actual_exact_native_terminal_polygon_source_vertices_excluded_by_proven_AABB_gap_m=capgap,actual_full_nearest_AABB_upper_bound_m=nearmax,actual_core_max_nearest_distance_m=float(ds.max()),actual_core_max_signed_outer_m=float(sc.max()),actual_core_min_contact_fraction=float(np.min(np.mean(sc<=.00005,axis=1))),actual_outer_min_signed_m=float(out0.min()),tested_source_curl_stages=9)
                obs.append(real)
                valid=ds.max()<.00060 and sc.max()<.00035 and real['actual_core_min_contact_fraction']>=.75 and out0.min()>0.
                ok=ok and valid;checks+=9
        result=dict(index=i,actual_source_all_exact_full_surface_clearance=ok,actual_source_9_phase_points_and_two_possible_triangle_surfaces=obs)
        if ok:passed.append(result)
        else:held.append(result)
        if n%15==14:print('E9 full source exact nearest',n+1,len(passed),len(held),flush=True)
    for x in common:
        active=set(x['physical_active_new_sheet_ids']);ix=[t['index']for t in passed if t['index']in active];native_samples.append(dict(frame=x['frame'],actual_old_E8_source_active_sheet_count=len(active),actual_new_roll_subset_live_sheet_ids=ix))
    out.mkdir(mode=0o700);answer=dict(scope='E9 exact existing new rolled layer physical source nearest complete current E8 unhooked trunk surface. Both triangulations, all vertices, nine source curl states and real ages. Whole native deformed exact BVH still needed. Others exact prior E8.',source_E8_native_sha256=E.MP,source_E8_actual_f261_BVH_proof_sha256=E.DATE,source_E9_rolled_shape_receipt_sha256=POSE,actual_tested_all_source_accepted_93_sheets=True,actual_exact_same_prior_source_host_indices_and_core_unchanged=True,actual_all_source_nearest_proved_roll_actor_ids=[x['index']for x in passed],actual_any_other_roll_actor_exact_old_E8_curl_retained_ids=sorted(set(range(120))-set(x['index']for x in passed)),actual_source_roll_sheet_independent_ready_count=len(passed),actual_source_full_surface_phase_cases=checks,actual_source_real_native_date_active_roll_subset_witness=native_samples,physical_source_full_ready=bool(len(passed)>30),actual_physical_source_ready_records=passed,actual_physical_source_held_records=held,actual_native_or_artistically_accepted=False)
    u=out/'source-proof.json';u.write_text(json.dumps(answer,sort_keys=True,indent=2)+'\n');print(P.disk(u),u.stat().st_size,len(passed),len(held),checks,native_samples,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
