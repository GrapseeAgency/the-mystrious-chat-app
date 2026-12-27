"""Exact conservative whole-age global AABB separation of new basal crown
changed region versus every old actual nonroot wood axis. Per exact joint
local and owner key interval, componentwise bilinear product bound preserves
possible old skin contacts; excludes only proven separated entire-life axes.
No native or narrow contact claim."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,plan,expected,out):
 assert not out.exists()and sha(plan)==expected;p=json.loads(plan.read_bytes());assert p['actual_new_topology_all_source_dates_pass']
 zpath=next(plan.parent.glob('*.npz'));assert sha(zpath)==p['actual_source_numeric_archive_sha256'];z=np.load(zpath);V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets']
 # All changed triangles include original ring1 and new basal roof; their
 # original upper-band ring2 neighbor points included conservatively.
 inds=set()
 for j in range(len(off)-1):
  a=flat[off[j]:off[j+1]];changed=np.any((a<11)|(a>=132))
  if changed:inds.update(a.tolist())
 c=V[:,sorted(inds),:].reshape(-1,3).astype('f8');lo=c.min(0);hi=c.max(0)
 E=orig.binding(base,'jac');K=E['K'];owner=orig.owner_path(base,'jac');assert sha(owner)==orig.OWNER_PINS['jac']['owner_archive_sha']
 a0=base/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json';assert sha(a0)=='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3';a=json.loads(a0.read_bytes());hist=a['stable_axis_history'];rows=[];assert len(hist)==802
 n=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(n)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(E['arr'],allow_pickle=False)as x,np.load(owner,allow_pickle=False)as o,np.load(n,allow_pickle=False)as m:
  for i in range(7,orig.RING_PINS['jac']['total_axes']):
   k=f'axis_{i:04d}';d=x[k+'_dates'];v=m[k+'_rings']if k+'_rings'in m else E['combined'].get(i,x[k+'_rings']);dd=o[k+'_dates'];g=o[k+'_uniform_scale'];l=o[k+'_location'];birth=float(dd[1]);t=np.unique(np.r_[d[d>=birth],dd[dd>=birth],birth,840.])
   assert np.all(np.diff(t)>0.)and np.min(g)>=0
   q=np.asarray([E['sample'](d,v,float(f)).reshape(-1,3)for f in t],dtype='f8');qlo=q.min(1);qhi=q.max(1);sc=np.interp(t,dd,g);lc=np.column_stack([np.interp(t,dd,l[:,j])for j in range(3)])
   product=np.stack([qlo[:-1]*sc[:-1,None],qlo[:-1]*sc[1:,None],qlo[1:]*sc[:-1,None],qlo[1:]*sc[1:,None],qhi[:-1]*sc[:-1,None],qhi[:-1]*sc[1:,None],qhi[1:]*sc[:-1,None],qhi[1:]*sc[1:,None]])
   L=product.min(0)+np.minimum(lc[:-1],lc[1:]);H=product.max(0)+np.maximum(lc[:-1],lc[1:]);low=L.min(0);high=H.max(0)
   sep=max(float(np.max(lo-high)),float(np.max(low-hi)))
   rows.append(dict(axis=i,actual_original_parent_axis=hist[i]['parent'],actual_original_parent_station=hist[i]['parent_station'],actual_exact_joint_intervals=len(t)-1,actual_conservative_global_world_aabb_min=low.tolist(),actual_conservative_global_world_aabb_max=high.tolist(),actual_global_separation_margin_m=sep,actual_proven_entire_life_disjoint=sep>K['TOL']))
 possible=[r['axis']for r in rows if not r['actual_proven_entire_life_disjoint']];safe=[r['axis']for r in rows if r['actual_proven_entire_life_disjoint']]
 result=dict(scope='Actual source all old nonroot wood axes conservative global entire-life AABB separation, exact local/owner joint intervals and bilinear bounds. Possible axes require actual narrow all halfdates. No native/optical claim.',actual_age_source_sha256=expected,actual_new_changed_region_global_aabb_min=lo.tolist(),actual_new_changed_region_global_aabb_max=hi.tolist(),actual_old_axes=len(rows),actual_proven_entire_life_disjoint_axis_count=len(safe),actual_possible_axes=possible,actual_total_exact_joint_intervals=sum(r['actual_exact_joint_intervals']for r in rows),rows=rows)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='rows'}))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve())
