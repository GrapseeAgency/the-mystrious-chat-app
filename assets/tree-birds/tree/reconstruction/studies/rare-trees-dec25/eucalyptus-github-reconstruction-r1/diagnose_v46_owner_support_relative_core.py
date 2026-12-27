"""Actual read-only V46 v3 owner-core threshold diagnostic. No geometry."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_v46_actual_root_tube_crest_transition_v2 import upper_root_envelope
from positive_root_chart_from_replayed_e5 import actual_grade
def H(b):return hashlib.sha256(b).hexdigest()
def main(cache,adult,out):
    assert not out.exists();b=(cache/'source-expectations.json').read_bytes();q=json.loads(b);B=q['blueprint'];r=(adult/'new-adult-bole-root-target.f32').read_bytes();v=np.frombuffer(r,'<f4').reshape(-1,3);L=np.asarray([B['report']['actual_integrated_root_plate']['shared_original_bole_vertex_indices']]+B['root_new_loops']);g=actual_grade(q['terrain']);p=v[L];support,tube,owner=upper_root_envelope(q,p[:,:,:2],g);rows=[]
    for i in range(26,34):
        mask=owner[1:-1]==i;assert mask.any();rows.append(dict(actual_owner=i,actual_interior_owner_count=int(mask.sum()),actual_max_owner_support=float(support[1:-1][mask].max()),actual_shared_point84_core_count=int(np.sum(mask&(support[1:-1]>.84)))))
    assert [x['actual_owner']for x in rows if x['actual_shared_point84_core_count']==0]==[29,30]
    p=dict(scope='Actual source geometry diagnosis: V46 v3 shared .84 support-core gate falsely assumes all eight source roots have equal surface chart prominence. Two existing physically partially buried/intersecting owners have measured peaks .524/.620; v4 must preserve each relative true owner core.',actual_parent_geometry_sha256=H(b),actual_prior_adult_target_sha256=H(r),actual_owner_rows=rows)
    out.write_text(json.dumps(p,sort_keys=True,indent=2)+'\n');print(json.dumps(p,sort_keys=True),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(k,type=Path)for k in ('cache','adult','out')];q=a.parse_args();main(q.cache,q.adult,q.out)
