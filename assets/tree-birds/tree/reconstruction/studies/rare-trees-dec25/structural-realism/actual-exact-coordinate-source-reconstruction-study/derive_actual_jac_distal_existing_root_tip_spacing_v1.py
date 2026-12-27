"""Distinct existing Jac distal root terminal repair, not lateral alteration.
Actual pre-existing collapsed ring11/12 cap created inherited old-root
self-contact (not a new lateral root issue). Correct only genuine latent
terminal two rings at original stored keys whose longer local source span is
already grown enough; no earlier dormant root claim. Keep original root socket
and ring0..10, endpoint centroid, all mature geometry, and source key dates.
Physical angular order transported from same root ring10, not fabricated root.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_actual_recovered_jac_lateral_socket_and_old_wood_focal_v1 import broad_sat,fan,SAT_PIN
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'actual-recovered-lateral-roundness-source-study'))
from verify_recovered_curved_section_physical_coverage_v1 import soil,footprint
def h(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def target_pose(p):
    p=np.asarray(p,dtype='f8');c=p.mean(1)
    chord=c[12]-c[10];distance=float(np.linalg.norm(chord))
    if distance<=.00005:return p.astype('f4'),None
    tangent=chord/distance
    off=p-c[:,None];r=np.sqrt(np.mean(np.sum(off**2,axis=2),axis=1))
    old_last=float(np.linalg.norm(c[12]-c[11]));reserve=min(.001,.30*distance)
    if old_last>=reserve:return p.astype('f4'),None
    # Preserve endpoint C12 and use one meaningful axial path between C10
    # and C12; a tiny but nonzero biologically tapered terminal cap. Angular
    # layout is transported from actual same-axis preceding source ring10.
    projection=off[10]-(off[10]@tangent)[:,None]*tangent[None]
    assert np.min(np.linalg.norm(projection,axis=1))>1.e-10
    dirs=projection/np.linalg.norm(projection,axis=1)[:,None]
    out=p.copy()
    for i,center in ((11,c[12]-reserve*tangent),(12,c[12])):
        radius=np.linalg.norm(off[i],axis=1)
        v=dirs*radius[:,None];v-=v.mean(0)
        out[i]=center+v
    out=out.astype('f4')
    assert np.array_equal(out[:11],p[:11].astype('f4'))
    drift=float(np.linalg.norm(out[12].astype('f8').mean(0)-c[12]))
    assert drift<1.e-7
    return out,dict(actual_local_source_span_m=distance,actual_original_last_center_separation_m=old_last,actual_candidate_last_center_separation_m=float(np.linalg.norm(out[12].astype('f8').mean(0)-out[11].astype('f8').mean(0))),actual_original_terminal_center_residual_m=drift,old_original_ring_radii_m=r[11:].tolist())
def main(base,ax):
    assert 1<=ax<=6
    e=original.binding(base,'jac')
    d,original_raw=e['original'][ax];old=e['lo'][ax];target=old.copy();rows=[]
    for j,f in enumerate(d):
        if f>=245:continue
        y,row=target_pose(old[j])
        if row is None:continue
        target[j]=y;rows.append(dict(frame=int(f),key_index=j,exact_old_full_key_sha256=h(old[j]),exact_new_full_key_sha256=h(y),actual_new_11_12_xyz_m=y[11:].astype('f8').tolist(),**row))
    assert np.array_equal(target[:,:11],old[:,:11]) and np.array_equal(target[d>=245],old[d>=245])
    assert np.array_equal(target[0],old[0]) # exact dormant seed basis
    p=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(p)==SAT_PIN
    K={};exec(compile(p.read_bytes(),str(p),'exec'),K)
    tf=e['tri'][ax]
    times=np.arange(198,270.01,.5);observations=[];held=[];old_held=[]
    # Source-exact terrain, preserve entire distal cap buried, not just
    # moving its microscopic terminal vertex and assuming hidden.
    S,_,_=soil(base/'structural-realism','jac',target[:,10:].reshape(len(d),-1,3).astype('f8'))
    for f in times:
        v=e['sample'](d,old,f).reshape(-1,3);y=e['sample'](d,target,f).reshape(-1,3)
        n0=n1=n=0
        for t in tf:
            c,H=broad_sat(v,t,v,t,K,True);n0+=len(H);n+=c
            c,H=broad_sat(y,t,y,t,K,True);n1+=len(H);n+=c
        deformed=not np.array_equal(v,y)
        grade=footprint(S,y[11*11:],f)
        if n0:old_held.append(float(f))
        if n1:held.append(float(f))
        observations.append(dict(frame=float(f),actual_old_host_self_contacts=n0,actual_candidate_host_self_contacts=n1,actual_root_tip_coordinates_changed=deformed,actual_candidate_full_distal_terminal_grade_upper_m=grade,actual_narrow_checks=n))
    active=[q for q in observations if q['frame']>=220]
    result=dict(scope='Distinct genuine distal tip spacing candidate on exact archived Jac root source. Only distal rings11/12 at eligible original stored keys changed; root collar and all mature geometry preserved. Full active old host source halfdate contact and distal terrain bound, no full dormant original seed contact or native photo claim.',species='jac',axis=ax,
        exact_original_crest_case_root_archive_sha256=h(old),exact_candidate_root_archive_sha256=h(target),actual_original_stored_key_count=len(d),actual_changed_keys=rows,
        actual_source_halfdates_checked=len(observations),actual_old_contact_halfdates=old_held,actual_candidate_contact_halfdates=held,
        actual_f220_270_active_old_host_candidate_self_contact_pass=all(q['actual_candidate_host_self_contacts']==0 for q in active),
        actual_f220_270_active_candidate_fully_buried_terminal_pass=all(q['actual_candidate_full_distal_terminal_grade_upper_m']<-.004 for q in active),
        actual_old_dormant_contact_dates_before_220_explicitly_not_repaired=True,actual_source_halfdate_witnesses=observations)
    print(json.dumps(result,separators=(',',':')))
    if not result['actual_f220_270_active_old_host_candidate_self_contact_pass'] or not result['actual_f220_270_active_candidate_fully_buried_terminal_pass']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),int(sys.argv[2]))
