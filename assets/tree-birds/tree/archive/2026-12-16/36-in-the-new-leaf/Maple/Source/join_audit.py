"""Merge same-semaphore low-peak origin and whole-crown audit legs."""
import hashlib,json,sys
from pathlib import Path
Q=Path(sys.argv[1]);J=Path(sys.argv[2])
G=lambda n: json.loads((Q/(n+'.json')).read_text())
O,N,C,V=map(G,('before-origin','after-origin','before-crown','after-crown'))
assert O['role']=='before'and C['role']=='before'and N['role']=='after'and V['role']=='after'
assert O['sha256']==C['sha256'] and N['sha256']==V['sha256']
assert O['curve']==N['curve'] and O['view']==N['view'] and C['crown']==V['crown']
for k,v in N['origin'].items():assert (v['fingerprint'],v['count'])==(O['origin'][k]['fingerprint'],O['origin'][k]['count']),k
r=dict(exact_parent_sha256=O['sha256'],exact_master_sha256=N['sha256'],native_origin=N['origin'],unchanged_established_instance_matrices=V['crown'],
       existing_origin_motion_curves_exact=O['curve']==N['curve'],cameras_and_editable_strips_exact=O['view']==N['view'],
       camera_count=sum(len(v['cameras'])for v in O['view'].values()),sampled_origin_visible_positions=sum(v['count']for v in N['origin'].values()),sampled_original_established_instances=sum(v['instance_count']for v in V['crown'].values()),
       child_scope='Compare native visible evaluated meshes of the ten origin actors, source animation curves, display matrices of protected seed and triangular leaves, stems and earlier release, full sampled established leaf stations and original cameras and strips.')
J.write_text(json.dumps(r,ensure_ascii=False,indent=2))
print('NATIVE OPENING AGE',r['sampled_origin_visible_positions'],r['sampled_original_established_instances'],r['camera_count'],flush=True)
