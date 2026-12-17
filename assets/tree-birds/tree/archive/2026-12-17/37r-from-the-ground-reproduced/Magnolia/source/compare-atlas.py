"""Compare all 208 named stage observations before/after, isolating the new low collar."""
import json,sys,hashlib
from pathlib import Path
o,n,d=map(Path,sys.argv[1:])
S='d388fdc892ac5a4b4788e15e1e4d30160eaa7dce89cb6b3ff984edfc2593deb1'
h=json.loads((d/'authoring.json').read_text());T=h['new_master_SHA256']
P={}
for tag in ('01','04'):
 all0=[];all1=[];J=[];other=[]
 for q in ('early','2-7','8-13','14-19','20-25'):
  name=f'whole-{tag}-{q}.json'
  a=json.loads((o/name).read_text());b=json.loads((n/name).read_text())
  assert a['master_sha256']==S and b['master_sha256']==T
  assert (a['tag'],a['scene'],a['part'])==(b['tag'],b['scene'],b['part'])
  all0+=a['observations'];all1+=b['observations'];J+=a.get('joins',[]);other+=b.get('joins',[])
 assert len(all0)==104 and all0==all1
 assert len(J)==len(other)==23
 for j,k in zip(J,other):
  assert {c:v for c,v in j.items()if c!='max_matching_trunk_world_vertex_jump_mm'}=={c:v for c,v in k.items()if c!='max_matching_trunk_world_vertex_jump_mm'}
 for j,k in zip(J,other):
  if j['max_matching_trunk_world_vertex_jump_mm'] is not None:
   assert k['max_matching_trunk_world_vertex_jump_mm'] is not None
 P[tag]=dict(observations_identical=len(all0),paired_year_joins_identical_trunk_tip=len(J),
  full_age_sample_rows=all1,old_window_tip_and_point_movement=J,new_window_tip_and_point_movement=other)
data=dict(parent_SHA256=S,new_master_SHA256=T,actual_phase_or_summer_census_observations_identical=sum(x['observations_identical']for x in P.values()),
 actual_chronological_dormant_return_trunk_tip_rows_identical=sum(x['paired_year_joins_identical_trunk_tip']for x in P.values()),
 exact_fields='Native plant clocks and stage counts, direct first-stage leaf census and evaluated woody height. Year-join current trunk canopy height and mesh size are exact. Low-collar local point motion is not claimed exact.',plantings=P,
 limitations='All 25 authored years in two native planting forms, sample dates only; not field phenology, every animation frame, physical exposure or live-app validation. Draw of Air baseline is not the unavailable earlier From the Ground file.')
(d/'proof'/'whole-life-ab.json').write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print(data['actual_phase_or_summer_census_observations_identical'],data['actual_chronological_dormant_return_trunk_tip_rows_identical'])
