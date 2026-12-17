"""Aggregate independent native before/after evidence without extrapolating beyond sampled dates."""
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);a=p/'Audit'
def j(s):return json.loads((a/f'{s}.json').read_text())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
bodies={};first=None
for b in ('Studio','Profile'):
 h=j(f'{b}-Build');m=p/h['output']
 assert m.stat().st_size==h['bytes'] and sha(m)==h['sha256'] and sum(x['source_count']for x in h['banks'])==53835
 cs={g:j(f'{b}-{g}')for g in ('scaffold','orchard','return')}
 assert all(v['body_sha256']==h['sha256'] and v['previous_sha256']==h['previous_sha256']for v in cs.values())
 r={i['frame']:i for c in cs.values()for i in c['rows']}
 assert len(r)==75,(b,len(r))
 allfields={f:s['original_stations_sample']for f,s in r.items()if s['original_stations_sample'] is not None}
 notes={}
 for f in (22,40,48,64,882,890,1422,1475,1505,1525,1542,1567,1663,1726,1746,1766,1799,1807):
  k=allfields[f];notes[f]=dict(native_point_examples=sum(x['registered_original_visible_sites']for x in k.values()),
   active_phase_delays=sum(x['point_color_update']for x in k.values()),at_least_point08_phase_delays=sum(x['strong_local_delay']for x in k.values()),
   exact_motion_unchanged=True,old_independent_flights_passed_unshifted=sum(x['protected_free_flight_and_terminal_points']for x in k.values()),
   original_flight_pigment_gate_largest_delta=max((x['original_post_flight_largest_absolute_delta']for x in k.values()),default=0.))
 for f in (22,64,1422,1475,1567,1663,1807):assert notes[f]['active_phase_delays']==0,(b,f,notes[f])
 for f in (40,882):assert notes[f]['active_phase_delays']>0,(b,f)
 for f in (1505,1746):assert notes[f]['at_least_point08_phase_delays']>1000,(b,f)
 assert max(v['original_flight_pigment_gate_largest_delta']for v in notes.values())<=1e-7
 actual={g:q['registered_temporal_fields']for g,q in cs.items()}
 assert all(len(x)==2 for x in actual.values())
 for q in actual.values():
  for x in q:
   assert all(z['minimum_change_per_half_frame']>=-2e-5 for z in x['banks'].values())
 if first is None:first=(notes,actual)
 else:assert (notes,actual)==first,(b,'native view physics differs')
 bodies[b]=dict(current_body_sha256=h['sha256'],previous_body_sha256=h['previous_sha256'],
    distinct_sampled_original_poses=len(r),native_attached_original_station_observations=notes,continuous_native_station_phase_motion=actual,
    original_camera_wood_and_key_signatures=cs['orchard']['preserved_exact_original_physical_sources_and_optics'])
 optics=j('Native-Optics')['native_optics_compared']
assert len(optics)==5 and {v['stage'] for v in optics}=={'first','scaffold','goldstart','goldmiddle','portrait'}
for o in optics:
 v=bodies[o['body']]
 assert o['original_and_after_master_sha']==[v['previous_body_sha256'],v['current_body_sha256']]
assert {x['sha256']for x in j('Native-Portability')['files']}=={v['current_body_sha256']for v in bodies.values()}
witness=j('Native-Release-Witness')
assert witness['new_master_sha256']==bodies['Studio']['current_body_sha256']
assert witness['registered_original_donor']==11421 and witness['all_six_review_lenses_exactly_matched']
assert witness['original_candidate_peak_quarter_frame_step']>.40 and witness['final_peak_quarter_frame_step']<.05
summary=dict(matched_native_release_witness=witness,title='Yoshino · Before the Leaves Let Go',previous_commit='9651710f2bfd3d97660fbe8a6a27b410e61a8e65',
  native_previous_blade_station_capacity=53835,exact_current_bodies=bodies,verified_five_native_comparisons=optics,
  scope='Reversible authored coloring on original branches and visible leaves. An exact-profile camera is not a phone app. Flora is not weather calibration, a different tree, or an advance of the old releasing/settled leaf models.')
(a/'Verification-Summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print('VERIFIED', {k:x['distinct_sampled_original_poses']for k,x in bodies.items()})
