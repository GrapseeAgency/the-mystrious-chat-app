"""Separate V2 source-only early primary branch arc-velocity easing.
The already stock-verified support lineage has real zero-length births
and seated caps; do not disrupt that. The original 12/14-frame scale
smoothstep and concurrently growing ring geometry together generate
a physical length speed pulse. Merely doubling the scale smoothstep
worsens most observed pulses. Optimize actual arc-length increments
instead, only before any direct child emerges on a primary axis with
zero directly owned organ actors. No new clocks, source keys or native
author here; candidate uses existing exact transform knots and requires
actual independent parent/sibling/whole scene integer and midpoint
contact gates before a native author.
"""
from pathlib import Path
import hashlib,json,sys,collections,warnings
import numpy as np
from scipy.optimize import linprog,OptimizeWarning
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=base/'structural-realism'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
pins={
'jac':dict(source='cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.author.json',M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f',archive='jacaranda-v3-offline-precompute-attempt1',R='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',owner='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz',T='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b',receipt='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-receipt.json',P='35bb3618ff67414ee7f360b8ef86c33091c00d2e18e4c8d7bcc401a98e860d7b',ids=[7,75,137,219,307,393,439,510]),
'silk':dict(source='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json',M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',archive='persian-v4-offline-precompute-attempt1',R='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',owner='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz',T='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486',receipt='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-receipt.json',P='e6a4b0db2021fee9e9291816ffcadd5b3eeeb01eabaa6ef6eb9f77511e3648a2',ids=[7,71,122,190,246,311,376])}
p=pins[slug];a=base/p['source'];r=root/'persian-jacaranda-reviewed-v4-v3'/p['archive']/'corrected-native-ring-arrays.npz';t=root/p['owner'];pr=root/p['receipt']
assert [sha(x)for x in(a,r,t,pr)]==[p[k]for k in ('A','R','T','P')]
au=read(a);prior=read(pr);W=au['stable_axis_history'];assert au['sha256']==p['M']and au['supported_juvenile_emergence_revision']['exact_transform_archive_sha256']==p['T']and au['supported_juvenile_emergence_revision']['exact_pure_precompute_receipt_sha256']==p['P']
rw={x['axis']:x for x in prior['axis_curves']};organ=collections.Counter(x['axis']for x in prior['organ_parent_and_gate_plan'])
actual_org=collections.Counter(x['axis']for kind in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses')for x in au[kind]);assert organ==actual_org
F=np.arange(1,841,dtype='f8');H=np.arange(1.,840.5,.5)
def centers(d,r,f):
 c=r.astype('f8').mean(2);k=np.clip(np.searchsorted(d,f,side='right'),1,len(d)-1);j=k-1;u=np.clip((f-d[j])/(d[k]-d[j]),0,1)
 return c[j]*(1-u[:,None,None])+c[k]*u[:,None,None]
def vec_interp(d,x,f):return np.column_stack([np.interp(f,d,x[:,i])for i in range(x.shape[1])])
def smooth(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def optimize(ll,gg,old,a,b,first):
 # All actual source frame numbers preserved. No advancing any existing
 # owner scale, no reversed length or size while opening.
 n=len(ll);D=np.diff(np.diag(ll),axis=0);A=float(np.max(np.abs(np.diff(old[a-1:b+2],n=2))))*.8
 assert A>0.
 # Bounded daily acceleration includes start from zero and end into
 # exact next inherited growth velocity, not just interior samples.
 vb=float(old[b+1]-old[b]);Q=np.vstack((D[0],np.diff(D,axis=0),-D[-1]));off=np.r_[0.,np.zeros(n-2),vb]
 mat=np.vstack((np.c_[D,-np.ones(n-1)],np.c_[-D,np.zeros(n-1)],np.c_[-np.diff(np.eye(n),axis=0),np.zeros(n-1)],np.c_[Q,np.zeros(n)],np.c_[-Q,np.zeros(n)]))
 rhs=np.r_[np.zeros(3*(n-1)),A-off,A+off];bound=[(.25*float(x),float(x))for x in gg]+[(0.,None)];bound[0]=(0.,0.);bound[n-1]=(1.,1.)
 # HiGHS receives one thread; do not let a short 30-variable source
 # calculation acquire a parallel numerical worker.
 with warnings.catch_warnings():
  warnings.filterwarnings('ignore',category=OptimizeWarning,message='Unrecognized options detected')
  res=linprog(np.r_[np.zeros(n),1.],A_ub=mat,b_ub=rhs,bounds=bound,method='highs',options={'threads':1})
  if not res.success:return None,None,None
  peak=float(np.max(np.diff(old[a:first])));limit=max(float(res.x[-1])*1.03,peak*.82);bound[-1]=(limit,limit)
  # Maximize retained old scale mass under the carefully smoothed
  # actual arc-speed limit: do not make unnecessary developmental delay.
  res2=linprog(np.r_[-np.ones(n),0.],A_ub=mat,b_ub=rhs,bounds=bound,method='highs',options={'threads':1})
 if not res2.success:return None,None,None
 assert np.max(mat@res2.x-rhs)<1.e-7
 return res2.x[:n],limit,A
rows=[];targets=[]
with np.load(r,allow_pickle=False)as z,np.load(t,allow_pickle=False)as own:
 for i in p['ids']:
  w=W[i];q=rw[i];assert w['id']==i and w['parent']==q['parent']==0 and organ[i]==0
  children=[v['id']for v in W if v['parent']==i];assert children
  first=min(rw[n]['supported_zero_size_birth_frame']for n in children)
  birth=q['supported_zero_size_birth_frame'];span=q['opening_span_frames'];end=min(birth+2*span,first-4)
  assert birth==w['born']and end>=birth+span+4 and end<first
  d=z['axis_%04d_dates'%i];v=z['axis_%04d_rings'%i];c=centers(d,v,F);L=np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1)
  dt=own['axis_%04d_dates'%i];ss=own['axis_%04d_uniform_scale'%i];loc=own['axis_%04d_location'%i]
  assert hd(ss)==q['actual_float32_scales_sha256']and hd(loc)==q['actual_float32_locations_sha256']and dt.tolist()==q['dates']
  assert np.array_equal(dt[(dt>=birth)&(dt<=end)],np.arange(birth,end+1))
  g=np.interp(F,dt,ss);old=g*L;a,b=birth-1,end-1;gg=g[a:b+1];ll=L[a:b+1]
  assert g[a]==0. and g[a+span]==1. and g[b]==1.
  s0,limit,A=optimize(ll,gg,old,a,b,first)
  # Preserve actual negative experiment: same scale smoothstep stretched
  # blindly, while native local ring geometry is concurrently growing.
  naive=g.copy();naive[a:b+1]=smooth(np.arange(b-a+1)/(b-a));old_peak=float(np.max(np.diff(old[a:first])));naive_peak=float(np.max(np.diff((naive*L)[a:first])))
  row=dict(axis=i,actual_native_object=w['native_object'],actual_original_birth_hinge_frame=birth,actual_original_owner_opening_span=span,actual_original_first_child_supported_birth_frame=first,actual_no_direct_native_organ_actors=True,actual_prior_native_direct_child_count=len(children),actual_old_and_candidate_handoff_frame=end,actual_original_pre_child_peak_arc_growth_m_per_source_frame=old_peak,actual_naive_extended_curve_peak_arc_growth_m_per_source_frame=naive_peak,actual_naive_extension_is_worse=naive_peak>old_peak)
  if s0 is None:
   row.update(selected=False,reason='bounded physical arc solver infeasible');rows.append(row);continue
  ns=ss.copy();nl=loc.copy();idx=np.flatnonzero((dt>=birth)&(dt<=end));assert len(idx)==len(s0)
  ns[idx]=np.minimum(ss[idx],s0.astype('f4'))
  assert np.all(ns<=ss)and np.all(np.diff(ns)>=-1.e-7)and ns[idx[0]]==0. and ns[idx[-1]]==1.
  assert np.array_equal(ns>0.,ss>0.) and np.all(ns[ss>0.]>=.249999*ss[ss>0.])
  changed=idx[ns[idx]!=ss[idx]]
  # Keep exact old world basal attachment point, using actual existing
  # local first-ring center and original native transform knots.
  fc=c[dt[changed]-1,0];delta=ss[changed].astype('f8')-ns[changed].astype('f8')
  nl[changed]=(loc[changed].astype('f8')+delta[:,None]*fc).astype('f4')
  assert np.array_equal(ns[:idx[0]+1],ss[:idx[0]+1])and np.array_equal(ns[idx[-1]:],ss[idx[-1]:])and np.array_equal(nl[:idx[0]+1],loc[:idx[0]+1])and np.array_equal(nl[idx[-1]:],loc[idx[-1]:])
  assert np.array_equal(nl[np.where(ns==ss)],loc[np.where(ns==ss)])
  ng=np.interp(F,dt,ns);result=ng*L;new_peak=float(np.max(np.diff(result[a:first])));red=1-new_peak/old_peak
  row.update(actual_candidate_peak_arc_growth_m_per_source_frame=new_peak,actual_peak_arc_speed_reduction_fraction=red,actual_max_owner_scale_lag=float(np.max(g-ng)),actual_candidate_pre_handoff_max_arc_acceleration_m_per_source_frame_squared=float(np.max(np.abs(np.diff(result[a-1:b+2],n=2)))),actual_original_same_interval_max_arc_acceleration_m_per_source_frame_squared=float(np.max(np.abs(np.diff(old[a-1:b+2],n=2)))))
  # The candidate must actually help, not churn geometry for a tiny
  # numerical improvement. Existing fixed first-child return kept.
  if red<.10 or old_peak-new_peak<.005:
   row.update(selected=False,reason='effect too small against actual original source');rows.append(row);continue
  assert new_peak<=limit+2.e-6 and row['actual_candidate_pre_handoff_max_arc_acceleration_m_per_source_frame_squared']<=A+2.e-6
  assert float(np.min(np.diff(result[a:b+1])))>=-1.e-7
  assert np.all(result<=old+1.e-7)and np.array_equal(result[:a+1],old[:a+1])and np.array_equal(result[b:],old[b:])
  # Independently measure actual parent attachment point equality at
  # all inherited integer and half-integer dates (the native absolute
  # ring and native object transform source are both linearly keyed).
  C=centers(d,v,H)[:,0];os=np.interp(H,dt,ss);gs=np.interp(H,dt,ns);ol=vec_interp(dt,loc,H);gl=vec_interp(dt,nl,H)
  assert np.array_equal(gs>0.,os>0.)
  assert np.array_equal(np.flatnonzero(gs>0.),np.flatnonzero(os>0.))
  residual=np.linalg.norm(C*gs[:,None]+gl-(C*os[:,None]+ol),axis=1);inte=float(np.max(residual[::2]));mid=float(np.max(residual[1::2]))
  assert inte<1.e-6 and mid<.0005
  row.update(selected=True,actual_integer_parent_cap_point_world_residual_m=inte,actual_half_integer_parent_cap_point_world_residual_m=mid,actual_all_source_after_handoff_existing_native_transforms_exact=True,actual_no_owner_size_advance=True,actual_all_integer_and_half_integer_positive_owner_support_dates_exact=True,actual_candidate_existing_native_transform_changed_key_count=len(changed));rows.append(row)
  targets.append(dict(axis=i,actor=w['native_object'],actual_original_transform_dates_sha256=hd(dt),actual_original_scale_payload_sha256=hd(ss),actual_original_location_payload_sha256=hd(loc),actual_candidate_scale_payload_sha256=hd(ns),actual_candidate_location_payload_sha256=hd(nl),actual_changed_native_integer_keys=[dict(source_stored_key_index=int(j),source_frame=int(dt[j]),old_scale_float32=float(ss[j]),old_location_float32_m=loc[j].tolist(),candidate_scale_float32=float(ns[j]),candidate_location_float32_m=nl[j].tolist())for j in changed]))
assert len(rows)==len(p['ids'])and len(targets)>0
out=dict(scope='Actual native source-derived early primary branch arc-speed smoothing candidate. Same original zero-size birth, unaided old growth material and all shape keys, true parent cap point, no direct old organs, all real child timings and mature/seasonal source exact. Old and candidate growth curve comparison is actual source geometry and real transform archive, not native render. Full physical shell/sibling/collision and native readback still required, no author acceptance.',source_master_sha256=p['M'],source_author_sha256=p['A'],source_exact_ring_archive_sha256=p['R'],source_exact_old_owner_transform_archive_sha256=p['T'],source_exact_old_supported_emergence_receipt_sha256=p['P'],species_slug=slug,actual_source_branch_velocity_rows=rows,actual_selected_primary_axes=[q['axis']for q in rows if q['selected']],actual_candidate_existing_native_transform_patches=targets,actual_no_new_native_key_dates_or_organs_or_geometry=True,actual_all_original_positive_owner_onset_and_half_integer_dates_preserved_for_selected_axes=True,actual_all_true_contact_gates_and_native_visual_acceptance_pending=True)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
