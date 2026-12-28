"""Mathematical interface diagnostic only; no real archived host in reset.
Uses synthetic skewed ring to reject index/cardinality and size errors, and
verifies +Y out along finite interpolated actual-input boundary. Never claim
source host restoration from this test.
"""
from pathlib import Path
import sys,json,hashlib,math,numpy as np
from silk_epigeal_actual_material_socket_binding_dec28_v1 import *
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(out):
 assert not out.exists()
 axis=unit((.12,-.06,1.));x=unit(cross(axis,(0,1,0)));y=unit(cross(axis,x));origin=(.003,.002,.04)
 ring=[add(origin,add(scale(x,(.0022+.00022*math.sin(k*7))*math.cos(k*2*pi/11)),scale(y,.0019*math.sin(k*2*pi/11))))for k in range(11)]
 nxt=[add(p,scale(axis,.008))for p in ring]
 rows=[]
 for angle in np.arange(0,2*pi,.17):
  s=resolve_exact_ring_socket(ring,nxt,float(angle),.00043);m=build_epigeal_candidate('cotyledon',1);v=transform_donor(m,s)
  aa,bb=(ring[i]for i in s['edge']);expect=add(scale(aa,1-s['edge_fraction']),scale(bb,s['edge_fraction']))
  assert norm(sub(expect,s['surface']))<1e-15 and norm(sub(s['surface'],s['socket']))>0 and norm(sub(v[0],s['socket']))<.001
  rows.append(dict(angle=float(angle),edge=s['edge'],interpolated_radius_m=s['radial_distance_m'],inset_m=s['inset_m']))
 held=[]
 for name,args in [('wrong_ring_cardinality',(ring+[nxt[0]],nxt,0.,.00043)),('oversize_host_socket',(ring,nxt,0.,.005))]:
  try:resolve_exact_ring_socket(*args)
  except AssertionError:held.append(name)
 assert len(held)==2
 r=dict(scope='Synthetic local mechanics only; not actual source, not native; exact actual old ring supplied and triangle clearance are mandatory later.',actual_model_scene_host_recovered=False,synthetic_ring_resolution_samples=len(rows),synthetic_size_cardinality_held=held,source_sha256=sha(D/'silk_epigeal_actual_material_socket_binding_dec28_v1.py'),candidate_source_sha256=sha(D/'derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3.py'),rows=rows)
 out.write_text(json.dumps(r,indent=2)+'\n');print(sha(out),out.stat().st_size)
if __name__=='__main__':main(Path(sys.argv[1]))
