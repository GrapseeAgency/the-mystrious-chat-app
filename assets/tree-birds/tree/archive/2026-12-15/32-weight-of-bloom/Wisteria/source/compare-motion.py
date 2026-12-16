"""Compare actual local seats, protected release matrices and optical margins."""
from pathlib import Path
import json, numpy as np,sys,hashlib
from collections import defaultdict
root=Path(sys.argv[1])
def read(k):return json.loads((root/k).read_text())
before=read('hirari-motion-read.json')
after=read('yuragi-motion-read.json')
plan=read('response-plan.json')
assert before['current_sha256']==after['parent_sha256']==plan['parent_sha256'] and before['pass_type']=='Hirari' and after['pass_type']=='Yuragi'
M=before['evaluated_axes'];N=after['evaluated_axes']
assert set(M)==set(N)==set(plan['chosen'])
dat=[];by=defaultdict(list);guards=[]
def gap(x,y):return float(np.abs(np.asarray(x)-np.asarray(y)).max())
for name,v in sorted(M.items()):
 assert set(v)==set(N[name]);q=plan['chosen'][name]
 for f,a in sorted(v.items(),key=lambda a:float(a[0])):
  b=N[name][f];t=float(f)
  assert set(a['lead_flowers'])==set(b['lead_flowers'])
  base=gap(a['unchanged_collar_vertices_local'],b['unchanged_collar_vertices_local'])
  axis=gap(a['native_axis_matrix'],b['native_axis_matrix'])
  assert base==axis==0. and a['native_source_weight']==b['native_source_weight'],(name,t,base,axis)
  X=np.asarray(a['ring_centres_local']);Y=np.asarray(b['ring_centres_local'])
  R=np.asarray(a['native_axis_matrix'])[:3,:3]
  A=np.linalg.norm((Y-X)@R.T,axis=1)*1e3
  if any(abs(t-f0)<=4. for f0 in q['native_release_dates']):assert A[-1]==0.
  if abs(t-round(t))<1e-7:
   val=dict(q['coefficients']).get(t,0.)
   assert abs(b['added_response_weight']-val)<.000002,(name,f,b['added_response_weight'],val)
  growth_ratio=b['axis_ring_length_mm']/a['axis_ring_length_mm']-1.
  assert abs(growth_ratio)<=.024,(name,t,growth_ratio)
  seats=[];optics=list(zip(a['optics'],b['optics']))
  for k,k0 in a['lead_flowers'].items():
   k1=b['lead_flowers'][k]
   assert gap(np.asarray(k0['matrix'])[:3,:3],np.asarray(k1['matrix'])[:3,:3])==0.
   assert k1['socket_axis_error_mm']<=max(.075,k0['socket_axis_error_mm']+.058),(name,f,k,k0['socket_axis_error_mm'],k1['socket_axis_error_mm'])
   optics.extend(zip(k0['optics'],k1['optics']))
   seats.append([k,k0['socket_axis_error_mm'],k1['socket_axis_error_mm']])
  assert not any((x[0]>0 and y[0]<=0) for x,y in optics),(name,f,'cross profile edge')
  assert not any((not x[1] and y[1]) for x,y in optics),(name,f,'new chrome hit')
  row=dict(axis=name,frame=t,tip_delta_world_mm=float(A[-1]),top_collar_delta_mm=base,
       relative_raceme_length_change=growth_ratio,original_twist_and_optics_unchanged=axis==0.,
       minimum_native_optic_inset=min(j[0]for i,j in optics),lead_pedicel_native_seats=seats)
  dat.append(row);by[name].append(row)
for k,x in before['guarded_release_pose_witnesses'].items():
 y=after['guarded_release_pose_witnesses'][k]
 assert x==y,(k,'protected release changed',set(x),set(y))
 guards.append([k,len(x)])
assert len(guards)>0 and set(before['guarded_release_pose_witnesses'])==set(after['guarded_release_pose_witnesses'])
sub=[a for a in dat if a['frame']!=int(a['frame'])]
leafs=[a[1:] for v in dat for a in v['lead_pedicel_native_seats']]
n=[p['tip_delta_world_mm']for p in dat if p['tip_delta_world_mm']>.04]
summary=dict(parent_sha256=before['current_sha256'],edited_sha256=after['current_sha256'],racemes=len(M),anchored_native_pedicels=sum(len(p['flowers'])for p in plan['chosen'].values()),same_axis_native_poses=len(dat),independent_subframe_poses=len(sub),
 originally_driven_flower_releases_exact=len(guards),exact_native_release_transforms=sum(y for x,y in guards),measured_lead_socket_poses=len(leafs),median_active_tip_delta_mm=float(np.median(n)),
 maximum_tip_delta_mm=float(max(n)),largest_measured_stalk_length_change_fraction=max(abs(v['relative_raceme_length_change'])for v in dat),
 peak_old_pedicel_gap_mm=max(p[0]for p in leafs),peak_new_pedicel_gap_mm=max(p[1]for p in leafs),maximum_added_seat_error_mm=max(p[1]-p[0]for p in leafs),
 protection='All owned collared vertices, axis transforms, and checked transformations around the inherited releases are exactly retained. The new field is native, visually weight-inspired and localized to selected flowering axes. Results are not field biomechanics, randomized simulations, universal contact checks or an installed profile.',releases=guards,records=dat)
assert n and summary['anchored_native_pedicels']>0
(root/'motion-readback.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1)+'\n')
print({k:v for k,v in summary.items()if k not in ('records','releases')})
