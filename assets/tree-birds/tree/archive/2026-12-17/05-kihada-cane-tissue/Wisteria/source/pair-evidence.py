"""Join the independently reopened stock Blender receipts, rejecting any non-surface change."""
import json,sys,hashlib
from pathlib import Path
B=Path(sys.argv[1])
def get(name):return json.loads((B/name).read_text())
def emit(out,q):
 with (B/out).open('x') as f:f.write(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
L0,L1=(get('kihada-lineage-'+x+'.json')for x in ('parent','portable'))
K0,K1=(get('kihada-motion-'+x+'.json')for x in ('parent','portable'))
A0,A1=(get('kihada-life-'+x+'.json')for x in ('parent','portable'))
author=get('kihada-author-v2.json'); repack=get('kihada-repack.json')
assert all(r['master_sha256']==author['parent_sha256']for r in [L0,A0]) and K0['sha256']==author['parent_sha256']
assert all(r['master_sha256']==repack['master_sha256']for r in [L1,A1]) and K1['sha256']==repack['master_sha256']
assert L0['counters']==L1['counters'] and L0['fingerprints']==L1['fingerprints']
emit('paired-exact-lineage.json',dict(parent=L0['master_sha256'],portable=L1['master_sha256'],counts=L1['counters'],fingerprints=L1['fingerprints'],scope=L1['scope']))
assert A0['frames']==A1['frames'] and A0['source_calendar']==A1['source_calendar']==[1,1092] and A0['linked_review']==A1['linked_review']==[1,1815]
emit('paired-whole-life.json',dict(parent=A0['master_sha256'],portable=A1['master_sha256'],source_calendar=A1['source_calendar'],
 linked_review=A1['linked_review'],exact_existing_phases=A1['frames'],scope=A1['scope']))
assert K0['source_and_camera_poses'].keys()==K1['source_and_camera_poses'].keys()
N=0; phases={};actors=set();lapsed=set();permanent={f'A · arm{i}'for i in range(6)}
for s,q in K1['source_and_camera_poses'].items():
 o=K0['source_and_camera_poses'][s]
 assert q['geometry']==o['geometry'] and q['camera']==o['camera'],s
 N+=len(q['geometry'])
 f=int(s);live=q['living_surface']
 assert live['held_old_inlets']==len(author['selected'])
 if f>=622 or f<269:assert live['max_flexible_fraction']==0.,(s,live)
 actors.update(live['active_names'])
 for n in author['selected']:
  if n in actors and q['geometry'][n][1] and f>=622:lapsed.add(n)
 phases[s]=dict(visible_actors=sum(v[1]for v in q['geometry'].values()),max_native_tender_envelope=live['max_flexible_fraction'],
   actors_with_nonzero_envelope=len(live['active_names']),protected_origins=live['held_old_inlets'],
   preserved_camera_count=len(q['camera']))
assert permanent.issubset(actors) and len(actors)>=61 and len(lapsed)>=60
assert K1['checked_station_count']>1000
emit('paired-stem-readback.json',dict(parent=K0['sha256'],portable=K1['sha256'],scope='Exact stock Blender reopened inherited world-vertex and saved repeat camera comparisons; maximum tender envelope is conservative, not used as measurement of color. Native optics are separate; no lab-clock or collision guarantee.',
 matched_cane_poses=N,native_point_stations=K1['checked_station_count'],six_primary_arms=sorted(permanent),
 at_least_one_active_sample=len(actors),observed_older_rest=len(lapsed),actual_sampled_frames=phases,attributes=K1['attribute_evidence']))
print('EXACT TUBE POSES',N,'NATIVE STATIONS',K1['checked_station_count'],'UNCHANGED SEASONS',len(A1['frames']),
      'VISIBLE EARLY CHANGES',len(actors),'OBSERVED HARDENED RETAINED',len(lapsed))
