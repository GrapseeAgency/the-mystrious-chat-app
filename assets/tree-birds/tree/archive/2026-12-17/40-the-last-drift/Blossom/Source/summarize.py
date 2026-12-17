"""Assemble the independent native evidence after both exact Blender bodies and optics were reopened."""
import sys,json,hashlib,math
from pathlib import Path
p=Path(sys.argv[1]);a=p/'Audit';j=lambda n:json.loads((a/n).read_text())
def sha(f):
 with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
result={};cross=None;cross_play=None;float_drift=0.
def same(x,y):
 global float_drift
 if type(x)is not type(y):return False
 if isinstance(x,dict):return x.keys()==y.keys()and all(same(x[k],y[k])for k in x)
 if isinstance(x,list):return len(x)==len(y)and all(same(a,b)for a,b in zip(x,y))
 if isinstance(x,float):
  d=abs(x-y);float_drift=max(float_drift,d);return d<1e-11
 return x==y
for body in ('Studio','Profile'):
 r=j(f'{body}-Build.json');bodypath=p/r['output_file']
 assert bodypath.stat().st_size==r['output_bytes']and sha(bodypath)==r['output_sha256']
 assert sum(x['old_seats']for x in r['continuation'])==24546 and len(r['continuation'])==4
 audits={k:j(f'{body}-{k}.json')for k in ('nursery','orchard','return')}
 assert all(q['input_sha']==r['input_sha256']and q['output_sha']==r['output_sha256']for q in audits.values())
 z={x['frame']:x for q in audits.values()for x in q['native_pose_rows']}
 assert len(z)==57 and all(q['native_other_plant_motion_and_wood_exact']for q in z.values())
 metrics={}
 for f in (836,1408,1415,1422,1649,1656,1663,1456,1567,1702,1775):
  q=list(z[f]['banks'].values())
  old=sum(b['old_above_lawn_13cm']for b in q);new=sum(b['new_above_lawn_13cm']for b in q)
  ohalf=sum(b['old_above_lawn_50cm']for b in q);nhalf=sum(b['new_above_lawn_50cm']for b in q)
  touched=sum(v['moving_positions_changed']for v in q)
  guard=[b['trace']for b in q if b['trace']]
  metrics[f]=dict(same_original_visible_petals=sum(v['same_old_visible_sites']for v in q),
    changed_flight_positions=touched,previous_more_than_13cm=old,now_more_than_13cm=new,
    previous_more_than_50cm=ohalf,now_more_than_50cm=nhalf,
    percent_reduction_above_lawn_13cm=0. if not old else 100*(1-new/old),
    traced_exact_old_departure=sum(p['begin']for p in guard),traced_exact_old_lawn_arrival=sum(p['landed']for p in guard))
 assert metrics[836]['changed_flight_positions']>100
 for f in (1422,1663):assert metrics[f]['percent_reduction_above_lawn_13cm']>25.
 for f in (1456,1567,1702,1775):assert metrics[f]['changed_flight_positions']==0 and metrics[f]['previous_more_than_13cm']==metrics[f]['now_more_than_13cm']
 tracks={n:r['original_same_donor_flight_samples']for n,r in audits.items()}
 assert all(len(t['frame_half_steps'])==3 for t in tracks.values())
 records=[b['trace']for rows in z.values()for b in rows['banks'].values()if b['trace']]
 assert all(x['begin_max_matrix_error']<=2e-6 and x['landed_max_matrix_error']<=2e-6 for x in records)
 summaries=dict(exact_reopened_body_sha256=r['output_sha256'],exact_source_parent_sha256=r['input_sha256'],checked_distinct_native_dates=len(z),
      original_shape_camera_and_clock_signatures=audits['orchard']['original_mesh_and_action_signatures'],
      same_date_flight_distributions=metrics,
      independently_traced_original_emission_states=sum(b['begin']for b in records),
      independently_traced_original_landing_states=sum(b['landed']for b in records),
      unchanged_named_detail_flight_matrix_samples=sum(b['exact_existing_detail_flight_samples']for b in records),
      actual_half_frame_motion=tracks)
 if cross is None:cross=z;cross_play=tracks
 else:
  assert same(cross,z),'within-view flight gauges differed cross-view'
  assert same(cross_play,tracks),'actual original donor tracks differed cross-view'
 result[body]=summaries
o=j('Matched-Optics.json')['views']
assert len(o)==4 and {x['stage']for x in o}=={'young','crossing','settling','portrait'}
for x in o:
 t=result[x['body']];assert x['both_input_masters']==[t['exact_source_parent_sha256'],t['exact_reopened_body_sha256']]
assert {p['sha256']for p in j('Native-Portability.json')['files']}=={z['exact_reopened_body_sha256']for z in result.values()}
out=dict(title='Yoshino · The Last Drift',source_commit='fadde8e7721ccdb5539ad62667614dfafbe3fe0c',
 raw_original_generic_source_sites=24546,paired_views=result,cross_view_maximum_derived_float_lookback_difference=float_drift,
 matched_sourced_native_optics=o,scope='Matched original birth and final lawn positions. Native authored aerodynamics, not an ambient wind, meteorology, or collision model; the Profile is not a real device run.')
(a/'Verification-Summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({b:r['same_date_flight_distributions']for b,r in result.items()},ensure_ascii=False,indent=2))
