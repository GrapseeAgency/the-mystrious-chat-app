"""Actual V16 early source collar continuity where basal compression
has nonzero temporal support; exact original V14 continuity proof retained
for every later axis after correction fades. Independent source only."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v14 import pose as old,inverse_smooth
from maple_source_age_pose_and_organ_clock_v16 import pose
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,prior,out):
    assert not out.exists();r=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(r);A=D['axis_records'];b=prior.read_bytes();P=json.loads(b);assert P['actual_candidate_ready'] and P['actual_parent_geometry_sha256']==H(r) and P['actual_tested_axis_count']==314;oldrows={a['axis']:a for a in P['actual_source_rows']};affected=[];unchanged=[]
    for a in A[1:]:
        i=a['id'];age=float(a['birth']+a['extension']*inverse_smooth(np.array(a['source_station_fraction'][1])));assert oldrows[i]['actual_first_ring_reach_age']==age
        if age-1e-6>=2.6:unchanged.append(i);continue
        ids=sorted(set(x for row in a['collar_rows']for x in row));V0,_,_=pose(D,age-1e-6);V1,_,_=pose(D,age+1e-6);delta=np.linalg.norm(V1[ids]-V0[ids],axis=1);m=float(delta.max());affected.append(dict(axis=i,actual_first_ring_reach_age=age,actual_existing_collar_vertices=len(ids),actual_new_two_microyear_transition_m=m,actual_old_two_microyear_transition_m=oldrows[i]['actual_max_two_microyear_transition_m'],actual_candidate_ready=m<.0005))
    assert len(affected)+len(unchanged)==314 and len(affected)>=4
    exact=[]
    for age in (2.6,2.600001,2.8,3.462105,4.7,8.,12.,27.5):
        a,_,_=old(D,age);b0,_,_=pose(D,age);assert np.array_equal(a,b0);exact.append(age)
    ok=all(x['actual_candidate_ready']for x in affected);out.mkdir(mode=0o700);q=dict(scope='Actual V16 first ring collar continuity at every affected source axis while early basal compression nonzero, prior exact V14 314-axis proof remains valid after exact correction fade at2.6y, audited representative exact full source poses. No native/art acceptance.',actual_prior_v14_continuity_proof_sha256=H(b),actual_source_parent_geometry_sha256=H(r),actual_affected_source_collar_rows=affected,actual_later_unchanged_source_axis_ids=unchanged,actual_representative_full_pose_exact_after_fade=exact,actual_candidate_ready=ok);(out/('source-proof.json'if ok else'held-proof.json')).write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_later_unchanged_source_axis_ids'},sort_keys=True),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('cache','prior','out')];q=p.parse_args();main(q.cache,q.prior,q.out)
