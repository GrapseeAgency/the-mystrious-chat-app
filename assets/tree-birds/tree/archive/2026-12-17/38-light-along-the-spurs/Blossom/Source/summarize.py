"""Summarize independent native evidence and assert exact boundary controls for both released views."""
import json,sys,hashlib
from pathlib import Path
W=Path(sys.argv[1]);a=Path(sys.argv[2]);D=a/'Audit'
j=lambda p:json.loads(p.read_text())
s0=j(W/'first.json')['frames'];s1=j(W/'return.json')['frames']
pre=[]
names=['03 • Axillary clusters','Fan | clustered flowers']
for p,q in zip(s0,s1,strict=True):
 assert q['frame']-p['frame']==241
 rr={}
 for n in names:
  x,y=p['banks'][n],q['banks'][n]
  delta=abs(y['scale2']-x['scale2'])
  assert x['n']==y['n'] and delta<.001
  rr[n]=dict(count_both=x['n'],earlier_scale_area=x['scale2'],return_scale_area=y['scale2'])
 pre.append(dict(first_frame=p['frame'],return_frame=q['frame'],banks=rr))
(D/'Repeated-Spring.json').write_text(json.dumps(dict(earlier_exact_parent_sha=j(W/'first.json')['source_sha'],
  repeated_matching_source_poses=pre,scope='Native field instance sums, not individual flower counts or measured projection.'),ensure_ascii=False,indent=2)+'\n')
rows={}
shared_field=None
for k in ('Studio','Profile'):
 built=j(D/f'{k}-Build.json')
 f=a/built['output_name']
 with f.open('rb')as h:assert hashlib.file_digest(h,'sha256').hexdigest()==built['output_sha256']
 phases=[j(D/f'{k}-{c}.json')for c in ('growth','opening','seasons')]
 life=j(D/f'{k}-Lifecycle.json')
 assert life['source_sha256']==built['input_sha256'] and life['current_sha256']==built['output_sha256']
 assert life['same_native_tree_and_lens'] and len(life['observations'])==13
 named=j(D/f'{k}-Named-Lenses.json')
 assert named['source_sha256']==built['input_sha256'] and named['current_sha256']==built['output_sha256']
 assert named['exact_control_comparisons']==39 and len(named['poses'])==13
 assert all(set(r['camera_controls'])=={'Yoshino | growing leader','Yoshino | whole specimen','Profile | 390 × 844'}for r in named['poses'])
 assert all(x['wood_and_view_exact'] and bool(x['edition_differences'])==(1571<x['frame']<1619) for x in life['observations'])
 life_readback=[dict(frame=x['frame'],stage=x['stage'],wood_height_m=round(x['reference']['wood_max_m'][2],4),
      visible_permanent_axes=x['reference']['visible_permanent_axes'],attached_leaf_instances=x['reference']['attached_leaf_instances'],
      observed_lens=x['reference']['camera']['name'])for x in life['observations']]
 assert all(o['prior_sha']==built['input_sha256'] and o['current_sha']==built['output_sha256'] for o in phases)
 A={u['frame']:u for o in phases for u in o['rows']}
 assert len(A)==46
 field=phases[0]['paired_return_field']
 assert all(x['paired_return_field']==field for x in phases)
 if shared_field is None:shared_field=field
 assert field==shared_field
 assert sum(p['paired_native_station_count'] for p in field.values())==24310
 def sector(f,n):
  x=A[f]['banks']['03 • Axillary clusters'];a=x['prior'][n];b=x['current'][n];assert a>0
  return 100*(b/a-1)
 angles={str(f):{'exposure_facing_percent':sector(f,'exposure_facing_proxy'),'shade_facing_percent':sector(f,'shade_facing_proxy')}for f in (1591,1594,1597,1619)}
 assert angles['1591']['exposure_facing_percent']>15 and angles['1591']['shade_facing_percent']<0
 assert all(v==0. for v in angles['1619'].values())
 active={p:q for p,q in A.items()if q['altered_opening_window']}
 assert len(active)==14
 assert all(q['wood_and_protected_realized_and_other_instances_exact']for q in A.values())
 for n in (1,58,78,181,1282,1358,1382,1456,1522,1567,1571,1619,1623,1688,1702):
  p=A[n];assert not p['altered_opening_window'];assert all(q['scale_changed_on_common']==0 for q in p['banks'].values())
 assert [sum(p['sites'] for p in built['chosen_site_summary']),sum(len(p['protected_flight_ids'])for p in built['chosen_site_summary'])]==[24310,3]
 rows[k]=dict(exact_master_sha256=built['output_sha256'],native_dates=len(A),rooted_sites=24310,
    original_three_flight_stations_exact=3,changed_opening_dates=len(active),calendars_and_cameras_exact=True,
    changed_axillary_corymbs_at_1591=A[1591]['banks']['03 • Axillary clusters']['scale_changed_on_common'],
    exact_paired_return_field=field,relative_axillary_scale_area_proxies_percent=angles,
    chosen_worst_spatial_drift_m=max(p['largest_anchor_displacement_m']for q in A.values()for p in q['banks'].values()),
    original_protected_misc_dates=[1,58,78,181,1282,1358,1382,1456,1522,1567,1571,1619,1623,1688,1702],
    whole_tree_same_lens_lifecycle=life_readback,exact_named_lens_samples=named['exact_control_comparisons'])
q=j(D/'Matched-Optics.json');assert q['current_sha']==rows['Studio']['exact_master_sha256'] and len(q['matches'])==4
r=dict(views=rows,same_exact_before_after_camera_setup=q['matches'],original_inside_tree_retained=True)
(D/'Verification-Summary.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(rows,ensure_ascii=False,indent=2))
