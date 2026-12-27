"""Actual true continuous world separation of final selected terminal source
from already exact root-foot/crest and upper cambial source modifications.
All source owner/key intervals and both actual polygon fans, tight quadratic
source vertex envelopes. Source only, unrelated contact/native optics separate.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_recovered_root_upper_continuous_world_merge_v2 import bound
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,out):
    assert not out.exists();D=Path(__file__).resolve().parent
    plan=D/'actual-rebuilt-silk-distal-safe-subset-plan-v3.json';assert sha(plan)=='0f48becd7674ec3baca98461d98434f2dff88a2ace6ebaaf63e287b98cd4260a'
    P=json.loads(plan.read_bytes());E=original.binding(base,'silk');K=E['K'];owner=original.owner_path(base,'silk');assert sha(owner)==original.OWNER_PINS['silk']['owner_archive_sha']
    A={};O={};T={};distal={};time={1.,840.}
    ids=set(E['ids'])|{x['axis']for x in P['actual_local_source_candidate_axis_rows']}
    with np.load(E['arr'],allow_pickle=False)as z,np.load(owner,allow_pickle=False)as q:
        for i in ids:
            k=f'axis_{i:04d}';d=z[k+'_dates'];v=z[k+'_rings'];A[i]=(d,v);T[i]=[K['indices'](*v.shape[1:3],f)for f in (0,1)]
            time.update(map(float,d))
            if i>=7:
                dd=q[k+'_dates'];g=q[k+'_uniform_scale'];l=q[k+'_location'];O[i]=(dd,g,l);time.update(map(float,dd))
    for row in P['actual_local_source_candidate_axis_rows']:
        i=row['axis'];d,v=A[i];assert hd(v)==row['actual_original_full_key_payload_sha256'];x=v.copy()
        for r in row['actual_native_patch_rows']:
            j=r['source_stored_native_key_index'];assert int(d[j])==r['source_frame']and hd(v[j])==r['actual_original_full_key_sha256']
            x[j,-2:]=np.asarray(r['actual_target_last_two_rings_float32_xyz_m'],dtype='f4');assert hd(x[j])==r['actual_candidate_full_key_sha256']
        assert hd(x)==row['actual_candidate_full_key_payload_sha256'];distal[i]=x
    assert len(distal)==21 and not set(distal)&set(E['lo'])and not set(distal)&set(E['hi'])
    def at(i,f):
        if i not in O:return 1.,np.zeros(3)
        d,g,l=O[i];return float(np.interp(f,d,g)),np.array([np.interp(f,d,l[:,j])for j in range(3)])
    def region(i,v,a,b,fan):
        d,x=A[i];u=E['sample'](d,x,a).reshape(-1,3);u1=E['sample'](d,x,b).reshape(-1,3);w=E['sample'](d,v,a).reshape(-1,3);w1=E['sample'](d,v,b).reshape(-1,3)
        changed=np.any(u!=w,axis=1)|np.any(u1!=w1,axis=1);tri=T[i][fan];ids=np.unique(tri[changed[tri].any(1)].reshape(-1))
        if not len(ids):return None
        g0,l0=at(i,a);g1,l1=at(i,b)
        if g0==g1==0:return None
        return bound(np.concatenate((u[ids],w[ids])),np.concatenate((u1[ids],w1[ids])),g0,g1,l0,l1)
    times=sorted(time);rows=[];held=[];total=0
    for a,b in zip(times,times[1:]):
        if b<=380:continue
        rv={k:[]for k in ('distal','lower','upper')}
        for key,src in (('distal',distal),('lower',E['lo']),('upper',E['hi'])):
            for i,v in src.items():
                for fan in (0,1):
                    w=region(i,v,a,b,fan)
                    if w is not None:rv[key].append((i,fan,w))
        if not rv['distal']:continue
        limits={};counts={}
        for key in ('lower','upper'):
            mn=1.e9;n=0
            for i,fi,(lo,hi)in rv['distal']:
                for j,fj,(ll,hh)in rv[key]:
                    gap=float(np.linalg.norm(np.maximum(0.,np.maximum(lo-hh,ll-hi))));mn=min(mn,gap);n+=1
                    if gap<=2.e-7:held.append(dict(interval=[a,b],pair=[i,fi,j,fj],region=key,separation_m=gap))
            limits[key]=mn if n else None;counts[key]=n;total+=n
        rows.append(dict(interval=[a,b],actual_source_region_pair_bounds=counts,actual_minimum_conservative_separation_m=limits))
    res=dict(scope='Exact actual safe distal subset continuous changed triangular regions with actual merged root/crest and upper source. Both old/new quadratic world vertex trajectories and both face fans; all exact source key/owner knots, positive geometric separation only.',species='silk',actual_safe_subset_source_plan_sha256=sha(plan),actual_total_union_intervals=len(times)-1,actual_active_distal_source_intervals=len(rows),actual_full_pair_bounds=total,actual_minimum_conservative_separation_m={k:min(x['actual_minimum_conservative_separation_m'][k]for x in rows if x['actual_minimum_conservative_separation_m'][k]is not None)for k in ('lower','upper')},actual_held_interval_pairs=held,actual_full_continuous_modified_region_separation_pass=not held,actual_other_unrelated_contacts_and_native_optics_separate=True,rows=rows)
    out.write_text(json.dumps(res,separators=(',',':'))+'\n');print(json.dumps({k:v for k,v in res.items()if k!='rows'}))
    if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
