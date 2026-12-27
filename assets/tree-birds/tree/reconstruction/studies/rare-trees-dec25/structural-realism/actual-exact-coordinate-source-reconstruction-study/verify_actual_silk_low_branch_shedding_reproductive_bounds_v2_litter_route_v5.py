"""Actual all 1290 flower/236 fruit source local action arrays and owner
transforms. Conservative donor bounding sphere at all halfdates after
low twig detach; any possible overlap held for triangle screen, no native."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 plan=D/'actual-silk-low-branch-shedding-source-v5/actual-silk-low-branch-shedding-source-receipt-v5.json';assert sha(plan)=='3dcbb59bdb906f18c8313694fe730fc4911399f7a906ceec8ec276b237229535'
 P=json.loads(plan.read_bytes());n=plan.parent/'actual-silk-low-branch-shedding-source-v5.npz';assert sha(n)==P['actual_candidate_numeric_sha256']
 fp=D/'actual-silk-existing-flower-actions-pure-v1/actual-silk-existing-flower-source-actions-receipt.json';fn=fp.parent/'actual-silk-existing-flower-source-actions.npz';assert sha(fp)=='3686e79dd622b07fa5eb3b75ce97c5eea709671d9171c3b42b43f396b8223c22'and sha(fn)=='23b1174bad34d30de65b7ef3af8c4d99e27ea3a6091e952011e9c537ad6fc4d0'
 ep=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';en=ep.parent/'actual-silk-organ-donor-source-numeric.npz';assert sha(ep)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(en)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d'
 rp=D/'actual-silk-native-fruit-pair-actions-pure-v1/actual-silk-fruit-pair-source-actions-receipt.json';rn=rp.parent/'actual-silk-fruit-pair-source-actions.npz';R=json.loads(rp.read_bytes());assert sha(rn)==R['actual_source_archive_sha256'] and R['actual_all_original_historical_pair_actor_actions_exact']and R['actual_native_pair_sites']==118
 O=orig.owner_path(base,'silk');assert sha(O)==orig.OWNER_PINS['silk']['owner_archive_sha'];times=np.arange(498,840.01,.5);B=[]
 with np.load(n,allow_pickle=False)as z:
  for j,r in enumerate(P['rows']):
   k=f'branch_{j:02d}';p=z[k+'_primary_cut_world_vertices'];s=z[k+'_secondary_world_vertices'];v=np.concatenate([p.reshape(-1,3),s.reshape(-1,3)])-z[k+'_center'];d=z[k+'_dates'];q=z[k+'_location'];m=Rotation.from_quat(z[k+'_quaternion_xyzw']).as_matrix();i=np.minimum(np.maximum(np.rint((times-d[0])*2).astype(int),0),len(d)-1);x=np.einsum('kc,tjc->tkj',v,m[i])+q[i,None,:];B.append((times>=d[0],x.min(1),x.max(1),r['axis']))
 rad={}
 with np.load(en,allow_pickle=False)as z:
  for r in json.loads(ep.read_bytes())['rows']:
   if not r['donor'].startswith('Actual flowering'):continue
   k=r['archive_tag'];v=z[k+'_positions'];assert hd(v)==r['actual_original_position_sha256'] and not r['actual_relative_key_names'];rad[r['donor']]=float(np.linalg.norm(v.astype('f8'),axis=1).max())
 with np.load(rn,allow_pickle=False)as z:
  for name,r in R['donors'].items():
   v=z[r['tag']+'_v'];assert hd(v)==r['positions_sha256'];rad[name]=float(np.linalg.norm(v.astype('f8'),axis=1).max())
 checks=0;nearest=float('inf');held=[];total=0
 with np.load(O,allow_pickle=False)as owners,np.load(fn,allow_pickle=False)as fl,np.load(rn,allow_pickle=False)as fr:
  for archive,r in [(fl,x)for x in json.loads(fp.read_bytes())['rows']]+[(fr,x[k])for x in R['rows']for k in ('green','dry')]:
   total+=1;C=r['actual_native_curves'];q={}
   for a in ('location','scale','hide_render','hide_viewport'):
    cols=[]
    for j in range(1 if a.startswith('hide')else 3):
     v=archive[C[a+':'+str(j)]['array']];assert hd(v)==C[a+':'+str(j)]['sha256']
     cols.append(v[np.clip(np.searchsorted(v[:,0],times,'right')-1,0,len(v)-1),1]if a.startswith('hide')else np.interp(times,v[:,0],v[:,1]))
    q[a]=np.column_stack(cols)
   i=r['axis'];assert np.array_equal(q['hide_render'],q['hide_viewport'])
   if i<7:g=np.ones(len(times));l=np.zeros((len(times),3));own=np.ones(len(times),bool)
   else:
    k=f'axis_{i:04d}';d=owners[k+'_dates'];s=owners[k+'_uniform_scale'];v=owners[k+'_location'];g=np.interp(times,d,s);l=np.column_stack([np.interp(times,d,v[:,j])for j in range(3)]);own=times>=d[1]
   vis=(q['hide_render'][:,0]<.5)&own&(q['scale'].max(1)*g>1e-8);center=q['location']*g[:,None]+l
   name=r.get('source_donor',r.get('donor'));radius=rad[name]*np.max(np.abs(q['scale']),axis=1)*g
   for valid,lo,hi,b in B:
    mask=vis&valid;checks+=np.count_nonzero(mask)
    if not mask.any():continue
    gap=np.maximum(np.maximum(lo-center,center-hi),0.);gap=np.linalg.norm(gap,axis=1)-radius;nearest=min(nearest,float(gap[mask].min()))
    for k in np.flatnonzero(mask&(gap<=2e-7)):held.append([float(times[k]),b,r['actor'],float(gap[k])])
 assert total==1526
 result=dict(scope='Actual original 1290 flowers+236 fruit actor source pose/visibility/owner and immutable exact donor bound, all persistent detached branch halfdate AABB vs donor enclosing sphere. No reproductive mesh reconstruction, unresolved overlap held.',actual_flower_source_sha256=sha(fp),actual_fruit_source_sha256=sha(rp),actual_branch_source_sha256=sha(plan),actual_reproductive_actors=total,actual_halfdates=len(times),actual_visible_reproductive_vs_branch_bounds=int(checks),actual_minimum_conservative_gap_m=nearest,actual_held_count=len(held),actual_held_rows=held,actual_pass=not held)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='actual_held_rows'}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
