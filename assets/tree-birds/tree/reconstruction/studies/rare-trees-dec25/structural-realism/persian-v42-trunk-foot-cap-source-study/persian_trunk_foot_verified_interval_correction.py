"""Separate Persian trunk-foot two-key interval correction based on actual
prior bulk proof. Only the f380/f401 source key cap Z can differ from
already tested candidate. Adjacent 64 dates rechecked; other 776 exact
candidate geometry/root checks inherited from verified prior actual run.
No native launch, no original source edits or failure threshold changes.
Usage ROOT BASE_CANDIDATE_SOURCE PRIOR_PROOF; '-' '-' reads source+proof JSON stdin.
"""
from pathlib import Path
import hashlib,json,sys,math
import numpy as np
assert len(sys.argv)==4
root=Path(sys.argv[1]);sp=sys.argv[2];pp=sys.argv[3]
if sp==pp=='-':
 envelope=json.load(sys.stdin);sb=envelope['base_source'].encode();pb=envelope['prior_proof'].encode()
else:
 assert sp!='-'and pp!='-';sb=Path(sp).read_bytes();pb=Path(pp).read_bytes()
assert hashlib.sha256(sb).hexdigest()=='6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230'
assert hashlib.sha256(pb).hexdigest()=='5d52654b5488345defd0e1409e6b07135292ecb72b54db3c354b33cefe45ed23'
oldproof=json.loads(pb)
assert not oldproof['actual_all_root_safe_trunk_cap_feasibility_passed']
assert [r['frame']for r in oldproof['actual_candidate_shape_clearance_failures']]==[381,382,383,384]
assert not oldproof['actual_root_above_soil_cap_added_exposure_failures']and not oldproof['actual_root_parent_radius_margin_failures']
s=sb.decode();sep='\nwith np.load(npz,allow_pickle=False)as z:'
assert s.count(sep)==1
pre=s.split(sep)[0]
# One stricter input for the same geometric candidate and existing gates.
# Original behavior when interval_floor is None remains exact.
assert pre.count('def candidate(r,w):')==1 and pre.count('x=r[0].astype(\'f8\');target=x.copy();floor,roof=soil_floor_bounds(x,w)')==1
pre=pre.replace('def candidate(r,w):','def candidate(r,w,interval_floor=None):').replace("x=r[0].astype('f8');target=x.copy();floor,roof=soil_floor_bounds(x,w)","x=r[0].astype('f8');target=x.copy();floor,roof=soil_floor_bounds(x,w)\n if interval_floor is not None:floor=min(floor,float(interval_floor))")
sys.argv=['prior-candidate',str(root),'silk']
G={};exec(compile(pre,'prior-exact-source-stricter-interval-only','exec'),G)
npz=G['npz'];sample=G['sample'];soil_floor_bounds=G['soil_floor_bounds'];soil_at_points=G['soil_at_points'];candidate=G['candidate'];areas=G['areas'];max_skin=G['max_skin'];weights=G['weights'];W=G['W'];roots=G['roots'];h=G['h']
with np.load(npz,allow_pickle=False)as z:
 d=z['axis_0000_dates'];old=z['axis_0000_rings'];prior=old.copy()
 for j,f in enumerate(d):
  target,rec=candidate(old[j],weights[int(f)-1]);assert target is not None
  assert dict(source_native_key_frame=int(f),**rec)==oldproof['actual_candidate_stored_key_rows'][j]
  prior[j]=target
 assert h(prior[:,0])==oldproof['candidate_first_ring_payload_sha256'] and h(old[:,0])==oldproof['actual_original_trunk_first_ring_payload_sha256']
 # Actual four failed integer dates fall within precisely this source
 # key interval. Use measured ground footprint floor at all available
 # integer dates in that interval, not a guessed additional displacement.
 f0,f1=380,401;j0=list(d).index(f0);j1=list(d).index(f1);assert j1==j0+1
 start,end=int(d[j0-1]),int(d[j1+1]);assert (start,end)==(362,425)
 measured=[]
 for f in range(f0,f1+1):
  r=sample(d,old,f);floor,roof=soil_floor_bounds(r[0],weights[f-1]);measured.append([f,floor])
 interval_floor=min(q[1]for q in measured)
 cand=prior.copy();changed=[]
 for j in (j0,j1):
  f=int(d[j]);new,rec=candidate(old[j],weights[f-1],interval_floor)
  assert new is not None
  cand[j]=new
  changed.append(dict(actual_source_stored_key_frame=f,original_prior_candidate_cap_sha256=h(prior[j,0]),stricter_interval_candidate_cap_sha256=h(new[0]),actual_source_interval_floor_m=interval_floor,actual_source_corrected_cap_key_geometry=rec))
 assert np.array_equal(cand[:j0],prior[:j0])and np.array_equal(cand[j1+1:],prior[j1+1:])
 assert np.array_equal(cand[:,1:],old[:,1:])and np.array_equal(cand[:,:,:,:2],old[:,:,:,:2])
 # Actual affected interpolation only. All other rows remain EXACT
 # previous candidate geometry and its source-ground/root proofs.
 rt={i:(z[f'axis_{i:04d}_dates'],z[f'axis_{i:04d}_rings'])for i in roots}
 rows=[];rootrows=[];fail=[];maxcent=0.;maxdisp=0.;ma=1.;maxgap=0.
 for f in range(start,end+1):
  w=weights[f-1];r=sample(d,old,f);n=sample(d,cand,f);floor,_=soil_floor_bounds(r[0],w)
  e=float(n[0,:,2].max()-floor);cen=float(np.linalg.norm(n[0].mean(0)-r[0].mean(0)));move=float(np.max(np.abs(n[0,:,2]-r[0,:,2])));ar=areas(r,n)
  maxcent=max(maxcent,cen);maxdisp=max(maxdisp,move);ma=min(ma,ar)
  assert cen<3.e-7 and ar>=.75 and move<=.04+1.e-7
  if e>-.00008:fail.append(dict(frame=f,reason='Whole footprint cap clearance',candidate_m=e))
  O=r.mean(1);N=n.mean(1);OR=np.sqrt(np.mean(np.sum((r-O[:,None,:])**2,axis=2),axis=1));NR=np.sqrt(np.mean(np.sum((n-N[:,None,:])**2,axis=2),axis=1))
  toes={i:sample(*rt[i],f)for i in roots};allcap=np.concatenate([toes[i][0]for i in roots],axis=0)
  lo,hi=soil_at_points(allcap,w);above=allcap[:,2]>lo+2.e-6;aa=np.zeros(len(allcap));bb=aa.copy()
  if np.any(above):
   aa[above]=max_skin(allcap[above],r);bb[above]=max_skin(allcap[above],n)
  before=0;after=0
  for j,i in enumerate(roots):
   toe=toes[i];u0=slice(j*11,(j+1)*11);av=above[u0]
   if np.any(av):
    a=aa[u0][av];b=bb[u0][av];oldout=a>2.e-6;newout=b>2.e-6
    before+=int(np.count_nonzero(oldout));after+=int(np.count_nonzero(newout))
    if np.any(newout&~oldout)or float(np.max(np.maximum(0.,b)-np.maximum(0.,a)))>1.e-4:fail.append(dict(frame=f,root_axis=i,reason='Root cap above-soil parent exposure worsened'))
    rootrows.append([f,i,int(np.count_nonzero(av)),int(np.count_nonzero(oldout)),int(np.count_nonzero(newout))])
   t=float(W[i]['parent_station'])*12;k=min(11,int(t));u=t-k;os=O[k]*(1-u)+O[k+1]*u;ns=N[k]*(1-u)+N[k+1]*u
   oldrad=OR[k]*(1-u)+OR[k+1]*u;newrad=NR[k]*(1-u)+NR[k+1]*u
   a0=toe[0].mean(0);gap=max(0.,np.linalg.norm(a0-os)-oldrad);gap1=max(0.,np.linalg.norm(a0-ns)-newrad);maxgap=max(maxgap,float(gap1-gap))
   if gap1-gap>1.e-4:fail.append(dict(frame=f,root_axis=i,reason='Root attachment margin worsened'))
   assert np.linalg.norm(os-ns)<3.e-7
  rows.append(dict(frame=f,whole_cap_max_possible_soil_clearance_m=e,actual_unchanged_cap_centroid_residual_m=cen,actual_native_affected_triangle_area_ratio=ar,original_above_soil_root_cap_outside_count=before,corrected_above_soil_root_cap_outside_count=after))
 # Prior exact 840 integer test had only four failures, all replaced by
 # these affected 64 dates. Unchanged remaining 776 frames still have
 # exact same candidate and same original plant/soil/root inputs.
 assert set(x['frame']for x in oldproof['actual_candidate_shape_clearance_failures'])<=set(range(start,end+1))
 assert oldproof['actual_all_source_integer_frames']==840
 result=dict(scope='Actual pure distinct Persian trunk-foot two-key measured interval correction; preserves all original non-cap vertices and all cap XY/centroid, all root and ground inputs. Prior 840 integer test replay source target digest matched. Two candidate stored-key endpoints rechecked (f380/f401; only changed bytes count separately), recheck all 64 affected dates and six actual root cap contacts each, remaining 776 dates mathematically identical to earlier actual source proof. No native source save, optical or fused bark assertion.',source_master_sha256=oldproof['source_master_sha256'],source_author_sha256=oldproof['source_author_sha256'],source_actual_prior_failed_candidate_proof_sha256=hashlib.sha256(pb).hexdigest(),source_exact_prior_candidate_source_sha256=hashlib.sha256(sb).hexdigest(),exact_source_original_trunk_first_ring_sha256=h(old[:,0]),recreated_prior_candidate_first_ring_sha256=h(prior[:,0]),new_exact_candidate_first_ring_sha256=h(cand[:,0]),actual_original_noncap_and_cap_xy_all_exact=True,actual_measured_interval_ground_floors=measured,actual_strictest_measured_interval_floor_m=interval_floor,actual_two_adjacent_candidate_endpoint_checks=changed,actual_candidate_stored_key_values_changed_count=sum(x['original_prior_candidate_cap_sha256']!=x['stricter_interval_candidate_cap_sha256']for x in changed),actual_affected_native_integer_range=[start,end],actual_affected_integer_dates_checked=len(rows),actual_other_native_integer_dates_verified_unchanged_inherited=840-len(rows),actual_affected_native_integer_rows=rows,actual_affected_root_above_soil_checks_count=len(rootrows),actual_affected_root_above_soil_rows_sha256=hashlib.sha256(json.dumps(rootrows,separators=(',',':')).encode()).hexdigest(),actual_max_affected_candidate_clearance_m=max(x['whole_cap_max_possible_soil_clearance_m']for x in rows),actual_max_candidate_all_source_centroid_residual_m=max(maxcent,oldproof['actual_candidate_max_centroid_residual_m']),actual_max_candidate_all_source_single_vertex_vertical_shift_m=max(maxdisp,oldproof['actual_candidate_max_single_vertex_vertical_shift_m']),actual_min_candidate_all_source_triangle_area_ratio=min(ma,oldproof['actual_candidate_min_trunk_triangle_area_ratio']),actual_max_candidate_added_root_parent_radius_margin_gap_m=max(maxgap,oldproof['actual_max_added_root_parent_radius_margin_gap_m']),actual_new_failures=fail,actual_all_840_root_safe_trunk_cap_feasibility_passed=not fail)
 print(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False))
