"""Actual first-ring source continuity, exact parent-only dependency scope.
Independently verify scoping against full source geometry for 19 diverse
actual axes/two dates each; then audit all 314 existing source collars.
No native claims."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v13 import pose as full
from maple_source_age_pose_and_organ_clock_v13_scoped import pose as scoped,inverse_smooth
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(cache,out):
    assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();p=json.loads((cache/'source-proof.json').read_bytes());assert H(raw)==p['actual_local_source_geometry_sha256'];D=json.loads(raw);A=D['axis_records'];rows=[];held=[];scoping=[]
    for a in A[1:]:
        i=a['id'];age=float(a['birth']+a['extension']*inverse_smooth(np.array(a['source_station_fraction'][1])));ids=sorted(set(x for row in a['collar_rows']for x in row))
        V0,_,_=scoped(D,age-1e-6,i);V1,_,_=scoped(D,age+1e-6,i)
        if i in (1,3,5,7,11,13,20,30,45,49,82,105,134,143,164,218,225,278,311):
            F0,_,_=full(D,age-1e-6);F1,_,_=full(D,age+1e-6);assert np.array_equal(F0[ids],V0[ids])and np.array_equal(F1[ids],V1[ids]),i;scoping.append(i)
        d=np.linalg.norm(V1[ids]-V0[ids],axis=1);mx=float(d.max());r=dict(axis=i,actual_first_ring_reach_age=age,actual_existing_source_vertex_count=len(ids),actual_max_two_microyear_transition_m=mx,actual_max_witness_vertex=ids[int(d.argmax())]);rows.append(r)
        if mx>.0005:held.append(r)
    assert len(rows)==314 and len(scoping)==19
    out.mkdir(mode=0o700);q=dict(scope='Actual first-ring source continuity over all 314 actual child source axes at ±1 microyear; exact parent-only source dependency scoping audited against full pose for 19 diverse axes /38 actual dates. No native or full between-date motion acceptance.',actual_parent_geometry_sha256=H(raw),actual_source_full_scoping_exact_axis_ids=scoping,actual_tested_axis_count=len(rows),actual_max_two_microyear_transition_m=max(x['actual_max_two_microyear_transition_m']for x in rows),actual_held_count=len(held),actual_held_rows=held,actual_candidate_ready=not held,actual_source_rows=rows);(out/('source-proof.json'if not held else'held-proof.json')).write_bytes(J(q));print(json.dumps({k:v for k,v in q.items()if k not in ('actual_held_rows','actual_source_rows')},indent=2),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('out',type=Path);q=a.parse_args();main(q.cache,q.out)
