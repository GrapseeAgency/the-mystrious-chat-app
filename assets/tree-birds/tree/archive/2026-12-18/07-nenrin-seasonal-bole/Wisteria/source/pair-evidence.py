"""Pair independent native before/after receipts. Do not seal if an earlier rendered pose, optic, stored lineage, or winter hold differs."""
from pathlib import Path
import json,sys
p=Path(sys.argv[1])
def j(n):return json.loads((p/n).read_text())
def out(n,q):
 with (p/n).open('x')as f:f.write(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
l0,l1=(j('nenrin-lineage-'+k+'.json')for k in ('parent','portable'))
a0,a1=(j('nenrin-life-'+k+'.json')for k in ('parent','portable'))
r0,r1=(j('nenrin-poses-'+k+'.json')for k in ('parent','portable'))
u=j('nenrin-author.json');h=j('nenrin-repack.json')
assert l0['master_sha256']==a0['master_sha256']==r0['main_master_sha256']==u['parent_sha256']
assert l1['master_sha256']==a1['master_sha256']==r1['main_master_sha256']==h['master_sha256']
assert l0['fingerprints']==l1['fingerprints'] and l0['counters']==l1['counters']
assert a0['source_calendar']==a1['source_calendar']==[1,1092] and a0['linked_review']==a1['linked_review']==[1,1815]
assert a0['frames']==a1['frames'] and len(a0['frames'])==22
assert r0['all_before_and_after_dates'].keys()==r1['all_before_and_after_dates'].keys()
assert r1['winter_poses_identical']==8
Q={}; cached_hidden_only=0; exact_pre_visible=0
for f,k in r1['all_before_and_after_dates'].items():
 old=r0['all_before_and_after_dates'][f]
 assert old['weight']==k['weight'] and old['source_optics']==k['source_optics']
 assert old['source_mesh_observations'].keys()==k['source_mesh_observations'].keys()
 hidden=[];visible_baseline=0;before=float(f)<=676.
 for n,x in k['source_mesh_observations'].items():
  q=old['source_mesh_observations'][n]
  assert q[:5]==x[:5],(f,n)
  if before and not x[2]:
   assert q==x,(f,n,'visible pre-growth source shape')
   visible_baseline+=1
  elif before and q!=x:
   assert x[2] and q[2] and k['weight']==0.,(f,n)
   hidden.append(n)
 cached_hidden_only+=len(hidden);exact_pre_visible+=visible_baseline
 Q[f]=dict(stock_weight=k['weight'],inherited_camera_count=len(k['source_optics']),native_coupled_surfaces=len(k['source_mesh_observations']),
  visible_pose_exact_before_new_growth=visible_baseline,hidden_cached_position_hash_mismatch_only=hidden)
out('paired-exact-lineage.json',dict(parent=u['parent_sha256'],portable=h['master_sha256'],domains=l0['fingerprints'],original_counts=l0['counters'],scope=l1['scope']))
out('paired-whole-life.json',dict(parent=u['parent_sha256'],portable=h['master_sha256'],matched_earlier_stages=a0['frames'],
 original_calendar=a1['source_calendar'],linked_review=a1['linked_review'],scope=a1['scope']))
out('paired-radial-growth.json',dict(parent=u['parent_sha256'],portable=h['master_sha256'],actual_native_control_poses=Q,
 winter_poses_identical=r1['winter_poses_identical'],exact_visible_pre_growth_surface_poses=exact_pre_visible,
 hidden_non_rendered_evaluated_cache_only_mismatches=cached_hidden_only,
 visibility_note='Before new growth, all original visible woody positions and original camera matrices match exactly. Reported cache-hash differences occur only in objects natively marked hide_render in both editors, with identical topology, transform, colour and saved mesh, actions and shape-key lineage. They do not create a visible early growth change.',
 mature_native_radial_growth=r1['mature_increments'],
 preserved_braid_spacing_and_native_triangles=r1['sampled_braid_spacing_and_topology'],scope=r1['scope']))
print('EXACT RADIAL READBACK',len(Q),r1['winter_poses_identical'],len(a0['frames']),len(u['targeted_native_surfaces']),r1['mature_increments']['1092']['radial_peak_mm'],exact_pre_visible,cached_hidden_only)
