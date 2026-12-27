"""Actual original individual leaf topology/material identity and exact
physical petiole pivot after species-specific lowered inclination and
gentle same-mesh distal sag. Source-only no native/optical approval."""
import argparse,sys,json,math,re,importlib.util,types,hashlib
from pathlib import Path
p=argparse.ArgumentParser()
for n in 'previous','candidate','manifest','vector-reference','output':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.manifest.read_text());assert all(sha(a.candidate/n)==h for n,h in m['prepared_source_sha256'].items())
sys.path.insert(0,str(a.candidate.resolve()));from plant_graph import graph
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);x=importlib.util.module_from_spec(spec);spec.loader.exec_module(x);return x
stub=load('vector_reference',a.vector_reference);mock=types.ModuleType('mathutils');mock.Vector=stub.Vector;sys.modules['mathutils']=mock
old=load('old_org',a.previous/'organs.py');new=load('new_org',a.candidate/'organs.py')
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
def avg(points):return tuple(sum(v[k]for v in points)/len(points)for k in range(3))
res=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 cfg,axes,sites=graph(slug);rho=slug.startswith('rho');rows=[]
 for i in range(8):
  x=old.upper_individual_leaf_geo(rho,cfg,i,M);y=new.upper_individual_leaf_geo(rho,cfg,i,M)
  assert x.f==y.f and x.mi==y.mi and len(x.v)==len(y.v) and x.leaf_count==y.leaf_count==1
  assert math.dist(avg(y.v[:6]),(0,0,0))<1e-12
  px,py=avg(x.v[12:18]),avg(y.v[12:18]);tx=math.atan2(px[2],math.hypot(px[0],px[1]));ty=math.atan2(py[2],math.hypot(py[0],py[1]))
  # same actual old mature spray and original flower/private reproductive donor
  x0,L=old.foliage_geo(rho,cfg,i,M);y0,L1=new.foliage_geo(rho,cfg,i,M);assert L==L1 and x0.v==y0.v and x0.f==y0.f and x0.mi==y0.mi
  x1=old.local_anthesis_donor(cfg,i,rho,M);y1=new.local_anthesis_donor(cfg,i,rho,M);assert x1.v==y1.v and x1.f==y1.f and x1.mi==y1.mi and x1.folded_v==y1.folded_v
  rows.append(dict(variant=i,actual_true_leaf_vertices=len(y.v),same_material_faces=True,actual_petiole_root_center_m=avg(y.v[:6]),old_petiole_inclination_deg=math.degrees(tx),new_petiole_inclination_deg=math.degrees(ty),actual_old_leaf_extent_m=max(math.dist(v,(0,0,0))for v in x.v),actual_new_leaf_extent_m=max(math.dist(v,(0,0,0))for v in y.v),old_leaf_tip_z_m=x.v[max(range(len(x.v)),key=lambda j:math.dist(x.v[j],(0,0,0)))][2],new_leaf_tip_z_m=y.v[max(range(len(y.v)),key=lambda j:math.dist(y.v[j],(0,0,0)))][2],actual_old_mature_spray_and_flower_donors_exact=True))
 assert all(x['new_petiole_inclination_deg']<x['old_petiole_inclination_deg'] for x in rows)
 res.append(dict(species=slug,actual_individual_leaf_donors=rows,original_graph_wood_clock_root_exact=all(sha(a.previous/n)==sha(a.candidate/n)for n in ('plant_graph.py','vascular_skin_final.py','surface_floor.py','animation_plan.py','root_refinement.py')),scope='Pure source donor morphology and exact fixed world seat center; actual native/optical acceptance pending.'))
 print(slug,'old mean',sum(x['old_petiole_inclination_deg']for x in rows)/8,'new mean',sum(x['new_petiole_inclination_deg']for x in rows)/8,flush=True)
a.output.write_text(json.dumps(res,indent=2,sort_keys=True)+'\n');print('SEALED',sha(a.output))
