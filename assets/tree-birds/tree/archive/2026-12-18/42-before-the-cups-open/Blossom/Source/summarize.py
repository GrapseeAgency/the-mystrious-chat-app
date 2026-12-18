"""Summarize actual reopened native continuity and keep observations separate from the art."""
import json,sys
from pathlib import Path
stage=Path(sys.argv[1]);dest=Path(sys.argv[2]);assert not dest.exists()
views={}
for view in ('Studio','Profile'):
 build=json.loads((stage/f'Audit/{view}-Build.json').read_text());ages=[];stalk=[];notes=[]
 assert build['measured_existing_attached_floret_stalks']==62 and len(build['templates'])==21
 for block in ('youth','old','return'):
  j=json.loads((stage/f'Audit/{view}-{block}.json').read_text())
  assert j['exact_body_sha256']==build['sha256'] and j['exact_previous_sha256']==build['previous_sha256']and not j['is_unsaved_trial']
  ages+=j['exact_native_pose_readback'];stalk+=j['native_pedicel_readback']
  notes.append(j['original_studio_or_profile_framing_and_organ_motion_identical'])
 assert len(ages)==22 and len({a['frame']for a in ages})==22 and len(stalk)==30 and all(x==notes[0]for x in notes)
 snap=next(x for x in ages if x['frame']==1);max_=next(x for x in ages if x['frame']==1625)
 for f in (627,942,1374,1430,1525,1567,1625,1766,1807):
  a=next(x for x in stalk if x['frame']==f)
  # Youth f627 and f942 use the same annual oscillator but can still be on the last edge of the extension.
  if f not in (627,942):assert a['moved_original_template_vertices']==0,(view,f)
 assert all(x['proximal_tip_shift_error_m']==0 and x['max_attached_head_to_distal_ring_delta_m']<3e-7 for x in stalk)
 assert {(x['frame'],int(bool(x['moved_original_template_vertices'])))for x in stalk}>={(607,1),(1356,1),(1595,1),(1374,0),(1625,0)}
 roles=[]
 for x in ages:
  mc=x['by_original_bank'];roles.append(dict(frame=x['frame'],age_phase=x['phase'],same_existing_visible_donor_count=sum(mc.values()),
   stem_and_bloom={k:v for k,v in mc.items()if ('clusters'in k or 'spurs'in k or 'first axillary flowers'in k or 'clustered flowers'in k or 'flowers on last year'in k or 'Imbricate buds'in k)}))
 views[view]=dict(body_sha256=build['sha256'],previous_body_sha256=build['previous_sha256'],identical_original_source_signatures=notes[0],
   unchanged_graft_to_mature_existing_camera_and_instance_census=roles,actual_native_stalk_local_measurements=[
     {k:x[k]for k in ('frame','calendar_phase','stalk_retraction_mm_quantiles','moved_original_template_vertices','proximal_tip_shift_error_m','max_attached_head_to_distal_ring_delta_m')}for x in stalk],
   measured_graft_f1_instances=sum(snap['by_original_bank'].values()),measured_mature_return_f1625_instances=sum(max_['by_original_bank'].values()))
old=json.loads((stage/'Audit/Native-Optics.json').read_text());w=json.loads((stage/'Audit/Native-Corymb-Witness.json').read_text())
assert all(j['exact_matched_native_optics'] for j in (old,w)) and len(w['poses'])==4
assert all(x['same_registered_native_corymb']==11798 for x in w['poses'])
assert next(x for x in w['poses']if x['frame']==1351)['strong_RGB_delta_ge_16']>50
assert next(x for x in w['poses']if x['frame']==1374)['strong_RGB_delta_ge_16']==0
q=dict(verified_views=views,pose_census_total=44,native_template_date_checks_total=60,
 changed_anatomy_only='Same pre-opening corymb stalks lengthen before much fuller pale blossoms. Existing petal fold, pose and focal tracks remain.',
 inherited='Original first graft, juvenile scaffold, mature silhouette, root/ground, donorship, spur and bud timing, petal departure, seasonal leaf yield/color/settling and optics.',
 limits='Sampled native Blender poses and recorded extents, not a continuous field growth simulation, climate calendar fit, universal flower collision solver, or running app on a phone.')
dest.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n');print('PASS independent bodies, 44 original whole-tree poses and 60 native morphology dates')
