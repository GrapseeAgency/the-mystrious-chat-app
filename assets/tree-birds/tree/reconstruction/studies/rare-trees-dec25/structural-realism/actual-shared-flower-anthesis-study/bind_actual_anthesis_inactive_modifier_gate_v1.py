"""Exact original native old actor gate and shared anthesis phase replay.
One new Geometry Nodes modifier per existing actor is needed only
while it is genuinely source-visible and not yet fully opened. Disable
the modifier at full original phase and while truly hidden, so original
shared mature donor geometry remains original rather than evaluating
thousands of redundant full-shape per-actor mesh copies. Source only.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
assert len(sys.argv)==3
folder=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
src=folder/('actual-'+slug+'-native-flower-inputs-v3-attempt1')
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def read(p):return json.loads(p.read_text())
r=src/'actual-native-flower-donor-and-actor-inputs-receipt.json';phase=folder/'actual-shared-anthesis-source-phase-attempt1'/(slug+'.json')
assert sha(r)=={'jac':'a894fc6e783e4eb3f7b7f5ce7b4e12337c170a9fc31503022947dfaebc359767','silk':'42c647b02b9801fc10167818309188c5e75f26cfd9c0fde6bc09735d272de31b'}[slug]
assert sha(phase)=={'jac':'d6ea7d4e6ede2e2562cdec4a909e0ff94bbc84d6e87582ebe7e1efa13c9fe387','silk':'ee3f5b042d51b7f8a6529ee186f1093e62c166746c5782a9a2a10e071a01bc47'}[slug]
R=read(r);P=read(phase);assert P['source_master_sha256']==R['source_master_sha256']and P['exact_narrow_native_actor_source_sha256']==sha(r)
own=src/R['actual_native_owner_source_path'];assert sha(own)==R['actual_native_owner_source_sha256']
owners=read(own)['actual_source_owners'];H=np.arange(1.,840.01,.5);F=H[H%1==0];I=H%1==0
def step(k,t):
 a=np.asarray(k,dtype='f4');assert np.all(np.diff(a[:,0])>0.);return a[np.clip(np.searchsorted(a[:,0],t,side='right')-1,0,len(a)-1),1]
def gate(k):return step(k,H)<.5
def lin(k):a=np.asarray(k,dtype='f4');return np.interp(H,a[:,0],a[:,1])
def knots(v):
 x=np.r_[0,np.flatnonzero(v[1:]!=v[:-1])+1];return np.column_stack([F[x],v[x].astype('f4')]).astype('f4')
parent={int(k):(gate(v['actual_owner_hide_constant_keys']),lin(v['actual_shared_uniform_owner_scale_keys']),v['actual_native_owner_action_source_sha256'])for k,v in owners.items()}
drows={}
for z in R['actual_six_original_native_donors']:
 p=src/z['path'];assert sha(p)==z['sha256'];drows[z['variant']]=len(read(p)['actual_vertices_xyz_float32_m'])
size=np.zeros(len(H),dtype='i4');vcount=np.zeros(len(H),dtype='i8');mcount=np.zeros(len(H),dtype='i4');output=[];total=0
for m in R['actual_native_flower_actor_readable_members']:
 f=src/m['path'];assert sha(f)==m['sha256'];q=read(f)
 for w in q['actual_existing_native_flower_actor_rows']:
  a=P['actual_per_existing_flower_actor_opening_scalar_rows'][w['actor_ordinal']];assert w['actor']==a['actor']and w['axis']==a['owner_axis']and w['actual_native_old_actor_action_sha256']==a['exact_original_actor_native_action_sha256']and w['variant']==a['variant']
  vg,gs,h=parent[w['axis']];assert h==w['actual_owner_action_source_sha256']==a['exact_source_owner_action_sha256']
  phase_k=np.asarray(a['actual_native_candidate_one_scalar_linear_phase_knots'],dtype='f4');assert hd(phase_k)==a['actual_new_scalar_phase_xyz_key_sha256'];z=lin(phase_k)
  act=gate(w['actual_existing_native_visibility_gate_constant_keys'])&vg
  local=np.column_stack([lin(k)for k in w['actual_existing_native_scale_xyz_keys']]);eff=np.where(act,local.max(1)*gs,0.)
  desired=act&(z<1.)
  gk=knots(desired[I]);actual=step(gk,H)>.5
  assert np.array_equal(actual,desired)
  changes=np.flatnonzero(actual[1:]!=actual[:-1])+1
  for j in changes:
   if act[j]and act[j-1]:
    assert actual[j-1]and not actual[j] and z[j]==1.
  assert all(not actual[2*(int(f0)-1)]for f0 in P['actual_protected_prior_visible_flower_source_dates'])
  size+=actual.astype('i4');vcount+=actual.astype('i8')*drows[w['variant']];mcount+=(actual&(eff>.06)).astype('i4')
  total+=len(H)
  output.append(dict(actor_ordinal=w['actor_ordinal'],actor=w['actor'],actual_existing_variant=w['variant'],exact_unchanged_actor_source_action_sha256=w['actual_native_old_actor_action_sha256'],new_native_modifier_enable_show_render_and_viewport_constant_keys=gk.tolist(),actual_new_modifier_enable_key_sha256=hd(gk),actual_exact_existing_source_phase_key_sha256=hd(phase_k),actual_all_1679_half_source_dates_exact_active_only_if_needed=True,actual_no_visible_modifier_switch_except_at_exact_old_expanded_phase=True))
assert len(output)==R['actual_native_existing_flower_actor_count']
i=int(np.argmax(size));j=int(np.argmax(vcount));k=int(np.argmax(mcount))
out=dict(scope='Actual pure source gating replay for original existing flowers. Single shared point-field Geometry Nodes modifier only when old native visibility gate and genuinely partial opening, disabled exactly once phase1 and when truly hidden. No original actor gates were changed, original mature shared geometry retained. Peak active mesh point counts are source upper-bound resource estimate; no measured Blender memory/runtime/native render or production proof.',species_slug=slug,source_master_sha256=R['source_master_sha256'],source_author_sha256=R['source_author_sha256'],exact_actual_native_input_sha256=sha(r),exact_actual_existing_actor_phase_plan_sha256=sha(phase),actual_existing_native_actor_count=len(output),actual_all_native_integer_and_half_date_modifier_gate_replay_count=total,actual_protected_full_shape_dates_zero_active_modifier_count=True,actual_source_max_concurrent_potentially_active_old_visible_modifier_count=int(size[i]),actual_source_peak_active_modifier_frame=float(H[i]),actual_source_max_concurrent_potentially_active_modifier_mesh_point_count=int(vcount[j]),actual_source_peak_active_modifier_point_frame=float(H[j]),actual_source_max_concurrent_nontrivial_visible_opening_modifier_count=int(mcount[k]),actual_source_peak_nontrivial_opening_modifier_frame=float(H[k]),actual_all_mature_full_phase_original_donor_no_active_modifier=True,actual_existing_actor_modifier_enable_rows=output)
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
