"""Actual old dry actor late source stage bounds, with fully retained old
actor/owner/material/scale/visibility and preserved previous actual optical
dates. Bind only after verified mature dry handoff, leave other existing
closed fruits and actual old later source withdrawal. Source-only.
Actual local valve and sample seed forecast remains conditional on real
native old geometry/seam, pedicel and world path. No native launch.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
PINS={
 'jac':('e1d27c254b5051f24a52d4d6c8e200d0bcd1be691333184b3cddcd17e1aa1f75','074a79548e7b2e1068858ef31a1f403ab584b079e0be094aa04d408f49b5254c','30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890','231ee25d2f589f1df8f6d825022b57cc6b7bf03eaac388ea1f2b1a89870a7a36','80e981de99ea8e0cca9839c8a0b06006fcd5e2a4bdd2c1d321e57f17332255a0'),
 'silk':('c48afc6dec4c25ac8a3fa974039c00fbfff3ebc7c748cb77e36be84960d629dd','cdd32a47b496875c2c59cdf130bfcd9c1e56bafbee0ff26c21b4a5aa8e0517bc','64d3673b6ed74d02276c97aca97b8d8b6feba7aaad6f5d1f42172019aa5a320d','a53ba651701efe55bd72500eeaea3916e99ca6d0f5b7c3b97153f4b605022050','f22d645ae12d510cf51593ed14a4c9809f882a015d0ee62fd4a4c1b28b2ca6b8')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def lin(k,H):
 x=np.asarray(k,dtype='f8');return np.interp(H,x[:,0],x[:,1])
def hide(k,H):
 x=np.asarray(k,dtype='f8');return x[np.clip(np.searchsorted(x[:,0],H,side='right')-1,0,len(x)-1),1]>.5
def main(folder,sp):
 prior=folder.parent/'actual-seasonal-organ-continuity-study';paths=[prior/'actual-single-shell-v1-attempt1'/(sp+'.json'),prior/'actual-independent-single-shell-v2-attempt1'/(sp+'.json'),prior/'actual-seasonal-census-v2-attempt1'/(sp+'.json'),folder/'actual-fruit-recipe-source-valve-forecast-v2-attempt1'/(sp+'.json'),folder/'actual-local-seed-packet-corridor-forecast-v2-attempt1'/(sp+'.json')]
 assert tuple(sha(p)for p in paths)==PINS[sp]
 P,I,C,V,S=map(read,paths);assert I['exact_source_candidate_sha256']==sha(paths[0])and I['actual_all_real_green_and_dry_unchanged_ends_subframe_exact']and I['actual_all_candidate_half_source_dates_exclusive_shell_and_root_seated']
 assert P['exact_native_old_fruit_census_sha256']==sha(paths[2]) and C['source_master_sha256']==P['source_master_sha256']==V['source_master_sha256'] and C['source_author_sha256']==P['source_author_sha256']==V['source_author_receipt_sha256']
 assert S['exact_source_valve_forecast_sha256']==sha(paths[3]);old={x['dry_actor']:x for x in C['actual_old_pair_sites']};sv={x['variant']:x for x in S['source_candidate_variant_rows']}
 rows=P['actual_native_candidate_all_exact_pair_rows'];assert len(rows)==len(old)==P['actual_selected_paired_sites']
 H=np.arange(1.,840.01,.5);F=H[H%1==0];peaks=[];out=[];selected=0;protected=[774,810]if sp=='jac'else[738,840];total=0
 for r in rows:
  x=old[r['dry_actor']];var=int(r['exact_original_dry_donor'].split()[-1]);assert r['exact_native_dry_actor_source_action_sha256']==x['actual_dry_owner_channel_sha256']and r['green_actor']==x['green_actor']and r['axis']==x['axis']and r['station']==x['station']and r['exact_native_shared_vertex_sha256']==sv[var]['actual_native_old_full_source_donor_sha256']
  gd=hide(r['new_green_hide_render_viewport_constant_knots'],H);dd=hide(r['new_dry_hide_render_viewport_constant_knots'],H);sc=np.column_stack([lin(k,H)for k in r['new_dry_scale_xyz_knots']]);pk=np.asarray(r['actual_original_dry_peak_scale_components']);assert np.all(pk>0)
  relative=np.min(sc/pk[None,:],axis=1);handoff=r['actual_source_original_dry_full_size_handoff_frame'];after=H>=handoff
  # All phases in this candidate are strictly after handoff. Existing
  # old dry native scale/pose/gates match the independently replayed
  # pre-existing late endpoint, even if earlier single-shell work is
  # later used. No source actor animation changed.
  assert np.all(gd[after&(~dd)]) and np.all(sc>=0)
  k=int(hashlib.sha256(r['dry_actor'].encode()).hexdigest()[:8],16);choose=(k%100)<(70 if sp=='jac'else 63)
  start=811+k%8 if sp=='jac'else 739+k%7;duration=17+(k//103)%7 if sp=='jac'else 17+(k//107)%7
  end=min(840,start+duration)
  allowed=(H>=start)&gd&(~dd)&(relative>=.72)
  if not np.any(allowed):choose=False
  if choose:
   contiguous=[]
   for d in range(start,end+1):
    j=int((d-1)*2)
    if allowed[j]and (d==start or allowed[j-1]):contiguous.append(d)
    else:break
   if not contiguous or contiguous[-1]-start<15:choose=False
   else:end=min(end,contiguous[-1])
  if choose:
   assert start>handoff and end>start
   knots=np.array([[1.,0.],[float(start),0.],[float(end),1.]]+([[840.,1.]]if end!=840 else []),dtype='f4')
  else:knots=np.array([[1.,0.],[840.,0.]],dtype='f4')
  z=np.interp(H,knots[:,0],knots[:,1]);rise=(z>0)&(z<1);visible=(~dd)&gd
  active=(z>0)&visible
  assert np.all(visible[rise]) and np.all(relative[rise]>=.72)and np.all(np.diff(z)>=0.) and np.all((z==0)|(H>handoff))
  for f in protected:
   j=int(2*(f-1));assert z[j]==0 or not active[j]
  # Actual new seed local exit path remains a conditional local model.
  # Existing real fruit remains anchored and original pose/scale. New
  # globally detached seed flight/landing MUST NOT be inferred from
  # local path: parent needs independent native source transform/contact.
  if choose:
   sr=[]
   for seed in sv[var]['candidate_local_source_seed_paths']:
    a=float(start+seed['source_true_escape_start_phase']*(end-start));b=float(start+seed['source_true_escape_exit_phase']*(end-start))
    assert start<a<b<=end and np.all(visible[(H>=a)&(H<=b)])
    sr.append(dict(illustrative_seed_id=seed['illustrative_seed_id'],local_conditional_egress_start_source_frame=a,local_conditional_egress_finish_source_frame=b))
   selected+=1;peaks.append(float(np.diff(z).max()))
  else:sr=[]
  total+=len(H)
  out.append(dict(actual_existing_dry_actor=r['dry_actor'],actual_existing_green_actor=r['green_actor'],actual_existing_owner_axis=x['axis'],actual_existing_material_station=x['station'],actual_exact_original_dry_actor_native_action_sha256=r['exact_native_dry_actor_source_action_sha256'],actual_exact_original_green_actor_native_action_sha256=r['exact_native_green_actor_source_action_sha256'],actual_exact_existing_dry_body_sha256=r['exact_native_shared_vertex_sha256'],actual_donor_variant=var,actual_real_source_dry_handoff_date=handoff,actual_late_old_dry_end=x['actual_dry_positive_size_dates_runs'][-1][1],actual_candidate_opening_selected=choose,new_separate_valve_phase_linear_knots=knots.tolist(),exact_phase_knots_sha256=hd(knots),actual_candidate_opening_visible_half_dates=int(active.sum()),actual_protected_original_visible_dates_unchanged=True,actual_old_existing_owner_scale_visibility_not_edited=True,conditional_local_seed_egress_source_dates=sr))
 assert len(out)==len(rows) and selected>0 and selected<len(rows)
 return dict(scope='Actual old-native existing actor/owner identity and independent old mature source unchanged endpoint bound to distinct new dry valve phase. Original existing actor source pose/scale/gate/green and woody parent untouched; protected actual earlier optical dates kept closed/no visible geometry change. Select illustrative subset of sufficiently mature visible dry fruits only; other fruits intentionally retain intact shells. Local source seed opening schedule conditional on actual native old donor/body/raised seam/pedicel, no globally detached flight or actual native render. Old dry withdrawal still uncorrected.',species_slug=sp,source_master_sha256=P['source_master_sha256'],source_author_sha256=P['source_author_sha256'],exact_existing_actual_source_pair_shell_plan_sha256=sha(paths[0]),exact_actual_independent_original_late_endpoint_proof_sha256=sha(paths[1]),exact_existing_actual_fruit_census_sha256=sha(paths[2]),exact_candidate_local_valve_source_forecast_sha256=sha(paths[3]),exact_candidate_local_seed_source_forecast_sha256=sha(paths[4]),actual_existing_dry_site_count=len(out),actual_new_valve_opening_selected_dry_sites=selected,actual_dry_sites_deliberately_held_original=len(out)-selected,actual_all_existing_dry_site_half_dates_examined=total,actual_protected_native_source_dates=protected,actual_maximum_one_half_date_candidate_phase_delta=max(peaks),actual_original_visibility_and_attachment_not_changed=True,actual_old_late_dry_withdrawal_not_fixed=True,actual_no_native_decode_or_launch=True,actual_existing_dry_site_new_valve_phase_rows=out)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PINS
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
