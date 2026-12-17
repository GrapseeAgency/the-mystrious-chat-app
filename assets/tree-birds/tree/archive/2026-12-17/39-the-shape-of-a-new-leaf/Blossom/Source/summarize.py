"""Assemble the exact paired native proof after independent audit and matched optical review."""
import sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[1]);a=p/'Audit';j=lambda q:json.loads(q.read_text())
def h(f):
 with f.open('rb')as z:return hashlib.file_digest(z,'sha256').hexdigest()
reads={};scopes=[];paired_rows=None;paired_motion=None
max_rounding_delta=0.
def same_readback(x,y):
 global max_rounding_delta
 if type(x) is not type(y):return False
 if isinstance(x,float):
  delta=abs(x-y);max_rounding_delta=max(max_rounding_delta,delta)
  return delta<=1e-12
 if isinstance(x,dict):return x.keys()==y.keys() and all(same_readback(x[k],y[k])for k in x)
 if isinstance(x,list):return len(x)==len(y) and all(same_readback(a,b)for a,b in zip(x,y))
 return x==y
for k in ('Studio','Profile'):
 r=j(a/f'{k}-Build.json')
 assert r['output_sha256']==h(p/r['output_file']) and r['output_bytes']==(p/r['output_file']).stat().st_size
 assert len(r['native_original_templates'])==22 and len(r['altered_bank_stations'])==6
 assert sum(q['source_points']for q in r['altered_bank_stations'])==47488
 scopes.append(r['source_commit'])
 chapter={n:j(a/f'{k}-{n}.json')for n in ('seed','young','scaffold','orchard','return')}
 assert all(o['input_sha']==r['input_sha256']and o['edited_sha']==r['output_sha256']for o in chapter.values())
 rows={f['frame']:f for o in chapter.values()for f in o['native_rows']}
 assert len(rows)>=85 and all(f['exact_original_wood_nonselected_and_buds']for f in rows.values())
 if paired_rows is None:paired_rows=rows
 else:assert same_readback(rows,paired_rows),'Studio and Profile are not the same native leaf poses'
 t={k:o['temporal_leaf_tracks']for k,o in chapter.items()if o['temporal_leaf_tracks']}
 seed_donor=j(a/f'{k}-seed-seats.json')
 assert seed_donor['input_sha']==r['input_sha256'] and seed_donor['edited_sha']==r['output_sha256'] and len(seed_donor['native_rows'])==3
 assert all(x['exact_original_wood_nonselected_and_buds'] for x in seed_donor['native_rows'])
 t['seed']=seed_donor['temporal_leaf_tracks']
 # Mature probe earlier version did not serialize a zero ambiguity series.
 for phase in t.values():
  for data in phase['banks'].values():
   data.setdefault('original_coincident_donors_excluded_at_each_half_frame',[0]*len(phase['dates']))
 assert any('maximum_anchor_to_original_point_m' in x for x in t['seed']['banks'].values())
 assert set(t)=={'seed','scaffold','orchard','return'}
 assert all(q['maximum_anchor_to_original_point_m']<=2e-5 for phase in t.values()for q in phase['banks'].values())
 if paired_motion is None:paired_motion=t
 else:assert same_readback(t,paired_motion),'Studio and Profile temporal continuity differs'
 def pack(f):
  z=list(rows[f]['banks'].values());b=sum(q['original_attached_area_scale_proxy']for q in z);c=sum(q['now_attached_area_scale_proxy']for q in z)
  return dict(frame=f,existing_leaf_instances=sum(q['original_visible_instances']for q in z),
      existing_instances_unfolding=sum(q['registered_narrower']for q in z),
      max_pose_delta_deg=max([0.]+[q['max_native_posture_difference_deg']for q in z]),
      max_anchor_delta_m=max([0.]+[q['common_anchor_delta_m']for q in z]),
      exact_already_mature_or_flight_matrices=sum(q['identical_matrices']for q in z),
      original_full_length_max_float_delta=max([0.]+[q['long_axis_scale_delta']for q in z]),
      normalized_width_by_length_area_proxy_delta_pct=(100*(c/b-1.0))if b else 0.)
 coverage={f:pack(f)for f in (1,100,836,840,1408,1649)}
 for f,n in ((1,10),(100,45),(836,4200),(840,4800),(1408,42000),(1649,42000)):
  assert coverage[f]['existing_instances_unfolding']>=n,f
 control=[pack(f)for f in (67,127,487,862,1327,1354,1456,1522,1545,1567,1578,1591,1688,1702)]
 assert all(x['existing_instances_unfolding']==0 and x['existing_leaf_instances']==x['exact_already_mature_or_flight_matrices']for x in control)
 reads[k]=dict(exact_master_sha256=r['output_sha256'],exact_parent_sha256=r['input_sha256'],distinct_native_control_and_motion_samples=len(rows),
   new_development_from_first_sapling_to_mature=coverage,unchanged_earlier_parent_summer_flight_winter_and_bloom=control,
   unchanged_native_data_signatures=chapter['orchard']['unchanged_original_archived_data'],
   same_leaf_temporal_tracks=t)
assert len(set(scopes))==1
o=j(a/'Matched-Viewing.json')
assert {(v['view'],v['shot'],v['frame'])for v in o['exact_views']}=={('Studio','graft',100),('Studio','scaffold',840),
   ('Studio','detail',103),('Studio','orchard',1408),('Profile','portrait',1649)}
for v in o['exact_views']:
 rr=reads[v['view']];assert v['original_canonical_input']==rr['exact_parent_sha256']and v['comparison_input']==rr['exact_master_sha256']
paths=j(a/'Native-Portability.json')['files']
assert {q['sha256']for q in paths}=={v['exact_master_sha256']for v in reads.values()}
assert all(not q['host_or_private_patterns_found']for q in paths)
result=dict(title='Yoshino · The Shape of a New Leaf',source_commit=scopes[0],continued_same_individual=True,paired_physical_readback_between_views=True,largest_cross_view_floating_report_difference=max_rounding_delta,
  native_readbacks=reads,matched_native_view_count=5,source_stations=47488,edited_original_banks=6,original_rolled_templates=22,
  scope='The same graft-to-orchard wood and attachment sites preserved. Leaf-width and petiole posture change during the original scalar growth envelope. Sampled native analysis and render, not clinical biology, real climate, device proof or collision simulation.')
(a/'Verification-Summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:dict(native_dates=rr['distinct_native_control_and_motion_samples'],growth=rr['new_development_from_first_sapling_to_mature'])for k,rr in reads.items()},ensure_ascii=False,indent=2))
