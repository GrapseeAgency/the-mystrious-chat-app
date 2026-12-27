"""Native existing flower actor owner-aware opening phases from original
exact scale/gate curves. Full expanded old donor on protected real prior
bloom dates and original mature peak, never re-close a visible bloom.
Each source actor/owner/transform/scale/visibility curve remains unchanged.
Stationary donor basal anatomy field independent of individual phase.
No native execution, calendar season invention or rendered art claim.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np,collections
assert len(sys.argv)==4
folder=Path(sys.argv[1]);slug=sys.argv[2];assert slug=='silk'
source=folder/('actual-'+slug+'-native-flower-inputs-v3-attempt1')
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
rp=source/'actual-native-flower-donor-and-actor-inputs-receipt.json';pin='42c647b02b9801fc10167818309188c5e75f26cfd9c0fde6bc09735d272de31b';assert sha(rp)==pin
R=read(rp)
D=Path(__file__).resolve().parent;exdir=D/'actual-silk-native-organ-donor-numeric-pure-v3';er=exdir/'actual-silk-organ-donor-source-numeric-receipt.json';assert sha(er)==sys.argv[3]
EX=read(er);assert EX['actual_flower_actor_source_channels']==R['actual_native_existing_flower_actor_count']==1290
Z=exdir/'actual-silk-organ-donor-source-numeric.npz';assert sha(Z)==EX['actual_source_numeric_archive_sha256'];arr=np.load(Z,allow_pickle=False)
op=D.parents[1]/'structural-realism/persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz'
assert sha(op)=='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486'
F=np.arange(1,841,dtype='f8');H=np.arange(1.,840.01,.5);I=H%1==0
def lin(k,t):
 q=np.asarray(k,dtype='f4').astype('f8');assert np.all(np.diff(q[:,0])>0.)
 return np.interp(t,q[:,0],q[:,1])
def gate(k,t):
 q=np.asarray(k,dtype='f4').astype('f8');assert q[0,0]==1. and np.all(np.diff(q[:,0])>0.)and np.all(np.isin(q[:,1],[0.,1.]))
 return q[np.clip(np.searchsorted(q[:,0],t,side='right')-1,0,len(q)-1),1]<.5
def runs(v):
 d=np.diff(np.r_[False,v,False].astype('i1'));return list(zip((np.flatnonzero(d==1)+1).tolist(),np.flatnonzero(d==-1).tolist()))
def source_phase(time,start,end):
 if start is None:return np.ones_like(time)
 return np.clip((time-start)/(end-start),0.,1.)
def compress(values):
 # Actual piecewise-linear phase is stored in few source knots; float32
 # roundoff at interior samples is avoided by deriving endpoints only.
 # Retain exact breakpoints where adjacent source slopes differ.
 d=np.diff(values);ix=np.r_[0,np.flatnonzero(np.abs(np.diff(d))>2.e-10)+1,len(values)-1]
 ix=np.unique(ix);k=np.column_stack((F[ix],values[ix])).astype('f4')
 p=np.interp(H,k[:,0],k[:,1]);assert np.max(np.abs(np.interp(F,k[:,0],k[:,1])-values))<1.e-8
 return k,p
parent={}
with np.load(op,allow_pickle=False)as z:
 for i in set(x['axis']for x in EX['actual_flower_actor_source_rows']):
  if i<7:parent[i]=(np.ones(len(H)),np.ones(len(H),dtype=bool),'persistent-basal-owner')
  else:
   k=f'axis_{i:04d}';d=z[k+'_dates'];g=z[k+'_uniform_scale'];l=z[k+'_location']
   parent[i]=(np.interp(H,d,g),H>=d[1],hd(np.column_stack((d,g,l)).astype('f4')))
protected=[474,510,810]if slug=='jac'else[534,840]
first_protected=474 if slug=='jac'else 534;return_protected=810 if slug=='jac'else 840
rows=[];total_visible=0;total_open=0;held=collections.Counter();wet_counts=collections.Counter();peak=0;allphase=0
for i,row in enumerate(EX['actual_flower_actor_source_rows']):
  ch=row['source_channels'];sc=[arr[ch['scale:'+str(j)]['array']]for j in range(3)]
  vg=arr[ch['hide_render:0']['array']];assert np.array_equal(vg,arr[ch['hide_viewport:0']['array']])
  if row['actual_exact_supported_visibility_gate']:vg=np.asarray(row['actual_exact_supported_visibility_gate'],dtype='f4')
  rr=dict(actor_ordinal=i,actor=row['actor'],axis=row['axis'],material_station=row['station'],native_donor_name=row['donor'],variant=row['donor'].rsplit(' ',1)[-1],actual_existing_native_scale_xyz_keys=sc,actual_existing_native_visibility_gate_constant_keys=vg,actual_native_old_actor_action_sha256=hashlib.sha256(json.dumps(ch,sort_keys=True,separators=(',',':')).encode()).hexdigest(),actual_owner_action_source_sha256=parent[row['axis']][2])
  wscale,wp,wh=parent[rr['axis']];assert wh==rr['actual_owner_action_source_sha256']
  native=np.column_stack([lin(k,H)for k in rr['actual_existing_native_scale_xyz_keys']]);g=gate(rr['actual_existing_native_visibility_gate_constant_keys'],H)&wp
  effective=np.where(g,native.max(1)*wscale,0.);full=effective[I];assert np.isfinite(effective).all()and np.min(effective)>=0.
  live=full>1.e-10;seasons=runs(live);assert len(seasons)==2,(rr['actor'],seasons)
  assert seasons[0][1]<700 and seasons[1][0]>700
  shape=np.ones(840);details=[]
  # Actual positive-visible interval (even tiny geometry). Protect
  # prior real scene review dates, keep full mature old basis no later
  # than actual first 90% physical size. A short actor is deliberately
  # held expanded rather than create a visibly abrupt shape transition.
  for s,(lo,hi)in enumerate(seasons):
   val=full[lo-1:hi];p0=float(val.max());assert p0>0.
   rise15=lo+int(np.flatnonzero(val>=.15*p0)[0]);rise90=lo+int(np.flatnonzero(val>=.90*p0)[0]);rise04=lo+int(np.flatnonzero(val>=.04*p0)[0])
   guard=first_protected if s==0 else return_protected
   start=max(lo-1,rise04-3);end=min(rise90,guard)
   eligible=end-start>=7 and end>=lo
   if eligible:
    # Hidden original gate enters with compact shape; no abrupt visible
    # resetting. Source linear scalar -> each spatial cohort eased.
    shape[lo-1:hi]=source_phase(F[lo-1:hi],start,end)
    wet_counts['first_open'if s==0 else'return_open']+=1
   else:
    shape[lo-1:hi]=1.;held['first_held'if s==0 else'return_held']+=1
   details.append(dict(actual_original_first_and_last_positive_source_integer_dates=[lo,hi],actual_original_peak_effective_scale=p0,actual_original_rise04_15_90_dates=[rise04,rise15,rise90],actual_protected_source_mature_date=guard,actual_new_opening_stage_start_end=[start,end]if eligible else None,actual_held_fully_open_due_short_or_protected_source_phase=not eligible))
  l0,h0=seasons[0];l1,h1=seasons[1]
  d0,d1=[x['actual_new_opening_stage_start_end']for x in details]
  if d0:
   shape[:l0-1]=source_phase(F[:l0-1],d0[0],d0[1])
  # The compact reset is in ACTUAL hidden source interval only. The
  # old source may have zero scale rather than render flag false; both
  # represent genuinely no visible native geometry.
  if d1:
   reset_end=min(l1-1,d1[0]);reset_start=max(h0+1,reset_end-18)
   assert reset_end-reset_start>=7 and np.max(full[reset_start-1:reset_end])==0.
   mask=(F>=reset_start)&(F<=reset_end);shape[mask]=1-(F[mask]-reset_start)/(reset_end-reset_start)
   mask=(F>reset_end)&(F<l1);shape[mask]=source_phase(F[mask],d1[0],d1[1])
  else:reset_start=reset_end=None
  if h1<840:shape[h1:]=1.
  k,half=compress(shape)
  assert np.all(half>=0.)and np.all(half<=1.)
  de=np.diff(half);actually_visible=effective>1.e-10
  # Only hidden periods may reset; no compact bud reversal during
  # original late blooming or petal senescence.
  assert not np.any((de<-1.e-8)&(actually_visible[:-1]|actually_visible[1:]))
  for f0 in protected:
   if effective[2*(f0-1)]>1.e-10:assert half[2*(f0-1)]==1.,(rr['actor'],f0,half[2*(f0-1)])
  for (lo,hi),d in zip(seasons,details):
   val=full[lo-1:hi];peak0=d['actual_original_peak_effective_scale'];at=np.flatnonzero(val>=.9*peak0)+lo;assert np.all(half[2*(at-1)]==1.)
  effective_phase=(effective>.06)&(half<1.);total_visible+=int(np.sum(effective>.06));total_open+=int(np.sum(effective_phase));peak=max(peak,float(np.max(np.abs(de))));allphase+=len(H)
  rows.append(dict(actor_ordinal=rr['actor_ordinal'],actor=rr['actor'],owner_axis=rr['axis'],material_station=rr['material_station'],actual_native_donor=rr['native_donor_name'],variant=rr['variant'],exact_original_actor_native_action_sha256=rr['actual_native_old_actor_action_sha256'],exact_source_owner_action_sha256=rr['actual_owner_action_source_sha256'],actual_original_scale_xyz_key_sha256=[hd(np.asarray(k,dtype='f4'))for k in rr['actual_existing_native_scale_xyz_keys']],actual_original_visibility_gate_constant_key_sha256=hd(np.asarray(rr['actual_existing_native_visibility_gate_constant_keys'],dtype='f4')),actual_original_two_visible_episodes=details,actual_new_hidden_only_reset_interval=[reset_start,reset_end]if reset_start else None,actual_native_candidate_one_scalar_linear_phase_knots=k.tolist(),actual_new_scalar_phase_xyz_key_sha256=hd(k),actual_new_visible_nontrivial_opening_half_date_count=int(np.sum(effective_phase)),actual_all_prior_protected_visible_bloom_dates_fully_original=True,actual_native_source_original_mature_peak_unchanged=True,actual_new_hidden_reset_only=True))
assert len(rows)==R['actual_native_existing_flower_actor_count']and [x['actor_ordinal']for x in rows]==list(range(len(rows)))
out=dict(scope='Real original existing flower actor scale/owner gates only, source-bound shared one-scalar per-actor local flower opening candidate. No original native actor/owner poses, visibility/scale, geometry or timeline changes. Protected actual bloom source dates and mature shape exactly original; compact reset only actual hidden periods. This is illustrative petal/filament anthesis not measured pollination, bud development, senescence physics, ordinary rendering or native proof.',species_slug=slug,source_master_sha256=R['source_master_sha256'],source_author_sha256=R['source_author_sha256'],exact_narrow_native_actor_source_sha256=pin,actual_original_native_flower_actor_count=len(rows),actual_protected_prior_visible_flower_source_dates=protected,actual_original_native_half_date_actor_phase_checks=allphase,actual_old_true_visible_effective_scale_gt_point06_half_pose_count=total_visible,actual_candidate_visible_nontrivial_opening_half_pose_count=total_open,actual_existing_flower_episode_active_opening_counts=dict(wet_counts),actual_existing_flower_episode_held_original_due_short_source_phase_counts=dict(held),actual_new_max_any_single_half_frame_phase_delta=peak,actual_existing_flower_actors_all_protected_visible_dates_full_original=True,actual_existing_flower_actors_all_actual_peak_dates_full_original=True,actual_all_compact_reset_only_while_old_source_genuinely_hidden=True,actual_per_existing_flower_actor_opening_scalar_rows=rows,actual_reconstructed_native_numeric_export_receipt_sha256=sha(er),actual_exact_reconstructed_owner_archive_sha256=sha(op),actual_original_historical_actor_phase_plan_byte_recovery_not_claimed=True)
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
