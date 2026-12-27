"""Actual all 3061 retained original leaf source local action arrays and owner
transforms. Conservative donor bounding sphere at all halfdates after
low twig detach including microscopic positive scale and all relative key convex displacement bounds; possible overlap held, no native."""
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
 plan=D/'actual-silk-low-branch-shedding-source-v4/actual-silk-low-branch-shedding-source-receipt-v4.json';assert sha(plan)=='21db398f5c0cb02652997dabf5d6e6da933fa2d4d1a0496cd441ebe15ceb2c10'
 P=json.loads(plan.read_bytes());n=plan.parent/'actual-silk-low-branch-shedding-source-v4.npz';assert sha(n)==P['actual_candidate_numeric_sha256']
 fp=D/'actual-silk-existing-leaf-actions-pure-v1/actual-silk-existing-leaf-source-actions-receipt.json';fn=fp.parent/'actual-silk-existing-leaf-source-actions.npz';assert sha(fp)=='e7076f892dc1f5b7d2f026b74c26b275f16805b9c2fb91fa72fde8713ab2250c'and sha(fn)=='3d5a3acbdce202c3489815cf68d9749c4031c05af6b92bbec432daec19924fa1'
 ep=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';en=ep.parent/'actual-silk-organ-donor-source-numeric.npz';assert sha(ep)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(en)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d'
 O=orig.owner_path(base,'silk');assert sha(O)==orig.OWNER_PINS['silk']['owner_archive_sha'];times=np.arange(498,840.01,.5);B=[]
 with np.load(n,allow_pickle=False)as z:
  for j,r in enumerate(P['rows']):
   k=f'branch_{j:02d}';p=z[k+'_primary_cut_world_vertices'];s=z[k+'_secondary_world_vertices'];v=np.concatenate([p.reshape(-1,3),s.reshape(-1,3)])-z[k+'_center'];d=z[k+'_dates'];q=z[k+'_location'];m=Rotation.from_quat(z[k+'_quaternion_xyzw']).as_matrix();i=np.minimum(np.maximum(np.rint((times-d[0])*2).astype(int),0),len(d)-1);x=np.einsum('kc,tjc->tkj',v,m[i])+q[i,None,:];B.append((times>=d[0],x.min(1),x.max(1),r['axis']))
 rad={}
 with np.load(en,allow_pickle=False)as z:
  for r in json.loads(ep.read_bytes())['rows']:
   if not r['donor'].startswith('Native twice-divided'):continue
   k=r['archive_tag'];v=z[k+'_positions'];assert hd(v)==r['actual_original_position_sha256']
   base=v.astype('f8');bound=float(np.linalg.norm(base,axis=1).max())
   for i,h in enumerate(r['actual_relative_key_sha256']):
    x=z[k+f'_shape_{i:02d}'];assert hd(x)==h;bound+=float(np.linalg.norm(x.astype('f8')-base,axis=1).max())
   rad[r['donor']]=bound
 checks=0;nearest=float('inf');held=[];total=0
 with np.load(O,allow_pickle=False)as owners,np.load(fn,allow_pickle=False)as fl:
  for archive,r in [(fl,x)for x in json.loads(fp.read_bytes())['rows'] if x['axis']not in (451,452,453,454)]:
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
 assert total==3061
 result=dict(scope='Actual original 3061 retained leaves source pose/visibility/owner and immutable donor bound including every shape target displacement, all persistent detached branch halfdate AABB vs donor enclosing sphere. All positive source leaf size above1e-8, including source old daylit microscopic scales and donor relative coordinate convex bound; unresolved overlap held.',actual_leaf_source_sha256=sha(fp),actual_branch_source_sha256=sha(plan),actual_retained_leaf_actors=total,actual_halfdates=len(times),actual_visible_leaf_vs_branch_bounds=int(checks),actual_minimum_conservative_gap_m=nearest,actual_held_count=len(held),actual_held_rows=held,actual_pass=not held)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='actual_held_rows'}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
