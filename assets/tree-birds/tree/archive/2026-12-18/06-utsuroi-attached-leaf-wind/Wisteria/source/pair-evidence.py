"""Pair the two independent native readbacks, refusing false lineage or altered pre-flight endpoints."""
from pathlib import Path
import json,sys
B=Path(sys.argv[1])
def get(n):return json.loads((B/n).read_text())
def out(n,k):
 with (B/n).open('x')as f:f.write(json.dumps(k,ensure_ascii=False,indent=2)+'\n')
parent=get('utsuroi-author.json')['published_parent_sha256'];new=get('utsuroi-repack.json')['master_sha256']
L0,L1=(get('utsuroi-lineage-'+v+'.json')for v in ('parent','portable'))
M0,M1=(get('utsuroi-motion-'+v+'.json')for v in ('parent','portable'))
T0,T1=(get('utsuroi-life-'+v+'.json')for v in ('parent','portable'))
assert L0['master_sha256']==M0['sha256']==T0['master_sha256']==parent
assert L1['master_sha256']==M1['sha256']==T1['master_sha256']==new
assert L0['counters']==L1['counters'] and L0['fingerprints']==L1['fingerprints']
assert T0['source_calendar']==T1['source_calendar']==[1,1092] and T0['linked_review']==T1['linked_review']==[1,1815]
assert T0['frames']==T1['frames'] and len(T1['frames'])==22
assert M0['dates'].keys()==M1['dates'].keys()
stamp={}
for f,m in M1['dates'].items():
 o=M0['dates'][f];assert o['native_camera']==m['native_camera'] and o['actors'].keys()==m['actors'].keys(),f
 for n,x in m['actors'].items():
  y=o['actors'][n]
  assert x['base']==y['base'] and x['pinned_vertices']==y['pinned_vertices'] and x['quiet_boundary']==y['quiet_boundary'],(n,f)
  assert x['peak_world_delta_mm']==0. if x['quiet_boundary']else x['peak_world_delta_mm']<=11.
 stamp[f]=dict(observed_count=len(m['actors']),protected_vertex_observations=sum(a['pinned_vertices']for a in m['actors'].values()),
   same_release_or_outside_count=sum(a['quiet_boundary']for a in m['actors'].values()),
   actual_shifted_count=sum(a['peak_world_delta_mm']>.2 for a in m['actors'].values()),
   max_world_delta_mm=max(a['peak_world_delta_mm']for a in m['actors'].values()))
assert M1['triangle_checks']['paired_visible_moving_triangles']>20000 and M1['triangle_checks']['normal_changes_over_right_angle']<200
assert M1['existing_release_windows']==123 and M1['real_sites']==110 and M1['shifted_actor_count']>90
out('paired-exact-lineage.json',dict(parent=parent,portable=new,counts=L1['counters'],fingerprints=L1['fingerprints'],scope=L1['scope']))
out('paired-whole-life.json',dict(parent=parent,portable=new,source_calendar=T1['source_calendar'],linked_review=T1['linked_review'],exact_earlier_ages_and_seasons=T1['frames'],scope=T1['scope']))
out('paired-attached-leaf-readback.json',dict(parent=parent,portable=new,fixed_key_seats=stamp,**{k:M1[k]for k in ['existing_release_windows','real_sites','all_world_pose_checks','shifted_pose_count','shifted_actor_count','native_boundary_controls','required_static_posed_matches','peak_normal_travel_world_mm','triangle_checks','retired_hidden_cache_isolated','frame_count','scope']}))
print('MATCHED ALL-STAGE AND RELEASE READBACK:',M1['all_world_pose_checks'],M1['native_boundary_controls'],M1['required_static_posed_matches'],M1['shifted_actor_count'],M1['peak_normal_travel_world_mm'])
