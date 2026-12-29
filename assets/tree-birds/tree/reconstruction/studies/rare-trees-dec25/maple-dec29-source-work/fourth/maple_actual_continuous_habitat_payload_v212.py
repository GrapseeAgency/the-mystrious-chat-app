"""Exact V208 mature payload with V211 physically connected continuous ground.
No camera crop, existing root/leaf/litter data unchanged. Source only."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,hab,out):
 p=(prior/'maple-coherent-mature-payload-v208-proof.json').read_bytes();P=json.loads(p);assert H(p)=='899615ec14003e2ec8d36af33650b662e8e5b39e3a9d8925acf1f3386db29f40';b=(hab/'maple-actual-continuous-habitat-v211-proof.json').read_bytes();Q=json.loads(b);assert Q['actual_old_central_vertices_and_faces_exact']and Q['actual_outer_boundary_margin_m']>100
 v=(hab/'maple-v211-continuous-terrain.f32').read_bytes();f=(hab/'maple-v211-continuous-terrain-faces.json').read_bytes();assert H(v)==Q['actual_outer_ground_vertex_sha256']and H(f)==Q['actual_outer_ground_face_sha256'];F=np.asarray(json.loads(f),'<i4');assert F.shape==(Q['actual_total_faces'],4);oldv=(prior/'actual-terrain-vertices.f32').read_bytes();oldf=(prior/'actual-terrain-loops.i32').read_bytes();assert v[:len(oldv)]==oldv and F.tobytes()[:len(oldf)]==oldf
 replacement={'actual-terrain-vertices.f32':v,'actual-terrain-loops.i32':F.tobytes(),'actual-terrain-polygon-start.i32':(np.arange(len(F),dtype='<i4')*4).tobytes(),'actual-terrain-polygon-total.i32':np.full(len(F),4,'<i4').tobytes()};out.mkdir(exist_ok=False);files={};changes={}
 for n,r in P['source_files'].items():
  original=(prior/n).read_bytes();assert H(original)==r['sha256'];d=replacement.get(n,original);(out/n).write_bytes(d);assert H((out/n).read_bytes())==H(d);files[n]={'sha256':H(d),'bytes':len(d)}
  if d!=original:changes[n]={'old':H(original),'new':H(d)}
 assert set(changes)==set(replacement)
 R=dict(P);R.update(scope='Actual exact V208 mature source plus V211 physically connected outer woodland landform; existing all 3414 physical leaves and root, wood, litter and old grade positions/face paths exact. Camera held; no native/artist claim.',actual_prior_V208_payload_sha256=H(p),actual_V211_proof_sha256=H(b),actual_terrain_vertices=Q['actual_total_vertices'],actual_terrain_faces=Q['actual_total_faces'],actual_new_ground_change_hashes=changes,actual_all_other_files_byte_exact=True,actual_fixed_camera_matrix=Q['actual_camera_matrix'],actual_fixed_camera_ground_outer_boundary_margin_m=Q['actual_outer_boundary_margin_m'],source_files=files)
 (out/'maple-coherent-mature-payload-v212-proof.json').write_bytes(raw(R));print(json.dumps({k: R[k]for k in ('actual_terrain_vertices','actual_terrain_faces','actual_all_other_files_byte_exact','actual_fixed_camera_ground_outer_boundary_margin_m')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','hab','out')];a=p.parse_args();main(a.prior,a.hab,a.out)
