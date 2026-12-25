"""Materialize exact readable trunk first-ring Z patch from verified pure
root-safe source candidates. No scene write/native execution. All output
coordinates decimal float32 values, not an opaque archive. Future native
author must verify original full ring/co/old pressure data and final hash.
Usage: ROOT jac|silk BASE_SOURCE INITIAL_OR_FINAL_PROOF FINAL_PROOF_OR_SAME
Use '-' '-' '-' to read a JSON envelope from stdin on read-only hosts.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
assert len(sys.argv)==6
base=Path(sys.argv[1]);slug=sys.argv[2];ap=sys.argv[3];bp=sys.argv[4];cp=sys.argv[5];assert slug in ('jac','silk')
if ap==bp==cp=='-':
 d=json.load(sys.stdin);sb=d['source'].encode();ib=d['initial'].encode();fb=d['final'].encode()
else:
 sb=Path(ap).read_bytes();ib=Path(bp).read_bytes();fb=Path(cp).read_bytes()
def h(x):return hashlib.sha256(x).hexdigest()
pins={'silk':('6a5274995c9288e2fbcc82a460bd4947de8e67b1cc8b2b0feff4c1caf8666230','5d52654b5488345defd0e1409e6b07135292ecb72b54db3c354b33cefe45ed23','bfc0e48ff8bb2e0c1c4201c78eec4d6b72c49653e64868736906643f728a2973'),'jac':('03238db348d372733c21ba5407a06cbd359e5a7ba65a53e90bab588f2e8e6022','6d06c859beeb40767707b8232be375e6bc92ac951a2ae60c7d4074386ae5015f','6d06c859beeb40767707b8232be375e6bc92ac951a2ae60c7d4074386ae5015f')}
assert (h(sb),h(ib),h(fb))==pins[slug]
initial=json.loads(ib);final=json.loads(fb)
assert initial['source_master_sha256']==final['source_master_sha256']
s=sb.decode();sep='\nwith np.load(npz,allow_pickle=False)as z:'
assert s.count(sep)==1;pre=s.split(sep)[0]
if slug=='silk':
 pre=pre.replace('def candidate(r,w):','def candidate(r,w,interval_floor=None):')
 pre=pre.replace("x=r[0].astype('f8');target=x.copy();floor,roof=soil_floor_bounds(x,w)","x=r[0].astype('f8');target=x.copy();floor,roof=soil_floor_bounds(x,w)\n if interval_floor is not None:floor=min(floor,float(interval_floor))")
 sys.argv=['bulk-source',str(base),'silk']
else:sys.argv=['adaptive-source',str(base)]
G={};exec(compile(pre,'exact-verified-candidate-materialization','exec'),G)
candidate=G['candidate'];weights=G['weights'];npz=G['npz'];HH=G['h']
with np.load(npz,allow_pickle=False)as z:
 d=z['axis_0000_dates'];old=z['axis_0000_rings'];target=old.copy()
 rows=initial['actual_candidate_stored_key_rows']if slug=='silk'else initial['actual_candidate_initial_stored_key_rows']
 assert len(rows)==len(d)
 for j,f in enumerate(d):
  r,rec=candidate(old[j],weights[int(f)-1]);assert r is not None and dict(source_native_key_frame=int(f),**rec)==rows[j]
  target[j]=r
 if slug=='silk':
  assert h(target[:,0].astype('f4').tobytes())==initial['candidate_first_ring_payload_sha256']
  for x in final['actual_two_adjacent_candidate_endpoint_checks']:
   f=x['actual_source_stored_key_frame'];j=list(d).index(f);floor=x['actual_source_interval_floor_m']
   assert HH(target[j,0])==x['original_prior_candidate_cap_sha256']
   r,rec=candidate(old[j],weights[f-1],floor);assert r is not None and rec==x['actual_source_corrected_cap_key_geometry']
   assert HH(r[0])==x['stricter_interval_candidate_cap_sha256'];target[j]=r
  want=final['new_exact_candidate_first_ring_sha256'];assert final['actual_all_840_root_safe_trunk_cap_feasibility_passed']
 else:
  assert not initial['actual_initial_cap_geometry_bad_integer_frames'] and not initial['actual_stricter_source_key_rows']
  want=initial['candidate_first_ring_payload_sha256'];assert initial['actual_all_root_safe_trunk_cap_feasibility_passed']
 assert HH(target[:,0])==want and np.array_equal(target[:,1:],old[:,1:])and np.array_equal(target[:,:,:,:2],old[:,:,:,:2])
 patches=[]
 for j,f in enumerate(d):
  if np.array_equal(target[j,0],old[j,0]):continue
  patches.append(dict(source_stored_native_key_index=j,source_stored_frame=int(f),exact_original_native_first_ring_float32_sha256=HH(old[j,0]),exact_target_native_first_ring_float32_sha256=HH(target[j,0]),original_cap_centroid_m=old[j,0].astype('f8').mean(0).tolist(),target_cap_centroid_m=target[j,0].astype('f8').mean(0).tolist(),actual_target_new_Z_m=target[j,0,:,2].tolist()))
 assert len(patches)==44
 r=dict(scope='Exact readable actual source root-safe first trunk cap Z patch, independently verified pure source. Each number is the exact decimal representation of float32 target Z for one known original cap vertex in native order. No rebuilding, no XY/centerline changes, no new root vertices or root toe movement, no native saved scene or optical claim.',species=G['G']['auth']['species'],source_master_sha256=G['M'],source_author_sha256=G['A'],source_exact_candidate_source_sha256=h(sb),source_actual_initial_pure_proof_sha256=h(ib),source_actual_final_pure_proof_sha256=h(fb),source_exact_original_ring_archive_sha256=G['sha'](npz),actual_original_wood_actor=G['W'][0]['native_object'],actual_original_native_first_ring_payload_sha256=HH(old[:,0]),actual_target_native_first_ring_payload_sha256=want,actual_old_trunk_native_key_count=len(d),actual_old_cap_vertex_count=11,actual_modified_stored_source_keys=44,actual_other_original_keys_unchanged=True,actual_all_old_noncap_vertices_and_cap_xy_exact=True,actual_source_patch_rows=patches)
 print(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',end='')
