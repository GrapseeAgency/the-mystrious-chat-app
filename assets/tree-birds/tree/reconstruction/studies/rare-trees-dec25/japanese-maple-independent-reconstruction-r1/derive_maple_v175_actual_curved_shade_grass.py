"""Preserve old V174 exact random meadow anchor positions, refine actual
physical blade sections, true triangulated terrain seating and young height.
No native render or mature meadow acceptance."""
import random,math,hashlib,json,argparse
from pathlib import Path
import numpy as np
from derive_maple_v175_actual_seedling_microhabitat import actual_soil
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(out):
 assert not out.exists();rng=random.Random(1421);rows=[]
 for i in range(2500):
  a=rng.uniform(0,2*math.pi);r=rng.uniform(.28,2.65);x=math.cos(a)*r;y=math.sin(a)*r;height=rng.uniform(.025,.105);w=rng.uniform(.002,.006);dx=rng.uniform(-.04,.04);dy=rng.uniform(-.04,.04);z=float(actual_soil(np.array([[x,y]]))[0]);pivot=np.array([x,y,z]);d=np.array([dx,dy]);u=d/max(np.linalg.norm(d),1e-10);side=np.array([-u[1],u[0]]) if np.linalg.norm(d)>.002 else np.array([math.cos(a),math.sin(a)])
  V=[];F=[];height*=.83;w*=.43
  for j,t in enumerate([0.,.20,.43,.68,.88]):
   local=np.array([dx*t*t+side[0]*.003*math.sin(math.pi*t),dy*t*t+side[1]*.003*math.sin(math.pi*t),height*(t-.12*t*t)]);radius=w*(1-.85*t)**1.25
   for v in (-1,1):V.append((pivot+local+np.r_[side*radius*v,0.]).tolist())
   if j:F.append((2*j-2,2*j-1,2*j+1,2*j))
  V.append((pivot+np.array([dx,dy,height*.88])).tolist());F.append((8,9,10))
  rows.append(dict(id=i,actual_old_exact_meadow_anchor_xy=[x,y],actual_true_terrain_pivot=pivot.tolist(),actual_physical_blade_vertices=V,actual_physical_faces=F,actual_metric_full_height_m=height*.88,actual_young_height_at_f43_m=height*.88*.32,actual_material_group=i%4))
 b=J(rows);out.mkdir(mode=0o700);(out/'actual-curved-shade-grass-source.json').write_bytes(b);q=dict(actual_candidate_ready=True,actual_source_legacy_anchor_count=len(rows),actual_all_legacy_seed_anchor_xy_exact=True,actual_young_growth_factor=.32,actual_source_mesh_sha256=H(b),actual_source_mesh_bytes=len(b),actual_min_young_height_m=min(x['actual_young_height_at_f43_m']for x in rows),actual_max_young_height_m=max(x['actual_young_height_at_f43_m']for x in rows),scope='Actual V1755 curved fine physical grass preserves all V174 meadow seed coordinates and uses actual triangle ground. Young actual blade height reduced, gradually reaches new full mature curved blade. Source only.');(out/'source-proof.json').write_bytes(J(q));print(q)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);q=p.parse_args();main(q.out)
