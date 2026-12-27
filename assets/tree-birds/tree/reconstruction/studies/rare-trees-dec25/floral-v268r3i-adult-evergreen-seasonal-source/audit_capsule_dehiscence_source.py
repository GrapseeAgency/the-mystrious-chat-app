"""Actual original external closed capsule donor face equality; independent
closed woody valve topology, fixed hinge opening and internal representative
seed fit. Source botanical dimensions and annual release clock only."""
import argparse,sys,hashlib,json,math,re,importlib.util,types,collections
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for n in 'engine','manifest','output','vector-reference':p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(a.manifest.read_text());assert all(sha(a.engine/n)==h for n,h in m['prepared_source_sha256'].items())
sys.path.insert(0,str(a.engine.resolve()))
spec=importlib.util.spec_from_file_location('vector_reference',a.vector_reference);vr=importlib.util.module_from_spec(spec);spec.loader.exec_module(vr);mock=types.ModuleType('mathutils');mock.Vector=vr.Vector;sys.modules['mathutils']=mock
from plant_graph import graph
from organs import fruit_geo,capsule_dehiscence_geo,frame_from_z,V
from animation_plan import flower_rows,fruit_maturity_rows,capsule_dehiscence_rows,evaluated_scalar_rows,scale_rows
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.engine/'author.py').read_text()))}
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 cfg,axes,sites=graph(slug);rho=slug.startswith('rho');donors=[]
 for j in range(8):
  old=fruit_geo(rho,cfg,j,M);g=capsule_dehiscence_geo(rho,cfg,j,M)
  assert set(g.capsule_original_face_map)==set(range(len(old.f)))
  for i,f in enumerate(old.f):
   mapped=g.capsule_original_face_map[i]
   assert [old.v[k]for k in f]==[g.v[k]for k in g.f[mapped]]and old.mi[i]==g.mi[mapped]
  assert len(g.capsule_valves)==(45 if rho else 3)and len(g.capsule_seed_ids)==(135 if rho else 3)
  valve_rows=[]
  for v in g.capsule_valves:
   vs=set(v['actual_outer_vertices'])|set(v['actual_inner_vertices']);faces=[x for x in g.f if all(i in vs for i in x)]
   edge=collections.Counter();direct=collections.Counter()
   for f in faces:
    for u,w in zip(f,f[1:]+f[:1]):edge[tuple(sorted((u,w)))]+=1;direct[(u,w)]+=1
   assert all(n==2 for n in edge.values()) and all(direct[(u,w)]==direct[(w,u)]==1 for u,w in edge)
   assert len(vs)-len(edge)+len(faces)==2
   hinge=v['actual_hinge'];err=max(abs(math.dist(g.v[i],hinge)-math.dist(g.capsule_fields[i][0],hinge))for i in vs);assert err<1e-10
   fixed=[i for i in v['actual_outer_vertices']if math.dist(g.v[i],hinge)<1e-12];assert fixed and all(math.dist(g.v[i],g.capsule_fields[i][0])<1e-12 for i in fixed)
   spread=max(math.dist(g.v[i],g.capsule_fields[i][0])for i in v['actual_outer_vertices'])
   assert spread>.002 if rho else spread>.010
   valve_rows.append(dict(capsule=v['capsule'],valve=v['valve'],actual_closed_valve_euler=2,actual_closed_valve_faces=len(faces),actual_hinge_rotation_isometry_error_m=err,actual_fixed_hinge_vertices=len(fixed),max_open_outer_source_displacement_m=spread))
  # Representative actual seed fit compared with conservative smooth
  # inner chamber envelope, using original source capsule transform.
  inside=[]
  for k,ids in enumerate(g.capsule_seed_ids):
   for i in ids:
    point=np.array(g.v[i]);assert g.capsule_fields[i][2]==1. and g.capsule_fields[i][0]==g.v[i]
    if rho:
     capsule=k//15;a0=capsule*math.tau/9;D=V((.66*math.cos(a0),.66*math.sin(a0),.75)).normalized();origin=D*.012+V((0,0,.002));xyz=frame_from_z(D);q=V(point)-origin
     local=[q.dot(t)for t in xyz];u=(local[0]/.00315)**2+(local[1]/.00315)**2+((local[2]-.009)/.00945)**2
    else:
     q=point-np.array((0.,0.,.015));u=(q[0]/.00759)**2+(q[1]/.00759)**2+(q[2]/.0105)**2
    inside.append(u)
  assert max(inside)<1.0
  donors.append(dict(variant=j,original_closed_capsule_faces=len(old.f),actual_original_closed_outer_coordinate_winding_material_faces_exact=True,actual_independent_woody_valves=valve_rows,actual_representative_seed_count=len(g.capsule_seed_ids),actual_seed_vertices_conservative_inner_chamber_normalized_max=max(inside),actual_new_total_vertices=len(g.v),actual_new_total_faces=len(g.f)))
 fruit=[s for s in sites if s['flower'] and s['phase']<.32];dates=[]
 for s in fruit:
  _,_,fr,_=flower_rows(s,rho);rows=scale_rows(fr);deh=capsule_dehiscence_rows(s,rho)
  release=next(f for f in range(570,650)if evaluated_scalar_rows(deh,f)>.90)
  shed=next(f for f in range(600,700)if evaluated_scalar_rows(rows,f)<.05)
  assert evaluated_scalar_rows(rows,release)>.98 and evaluated_scalar_rows(rows,shed-1)>.98 and shed>release
  dates.append((release,shed))
 row=dict(species=slug,actual_original_donor_faces_preserved=True,actual_45_or_3_valves_per_donor=45 if rho else 3,representative_actual_seed_count_per_donor=135 if rho else 3,all_actual_woody_valves_closed_oriented_manifold=True,actual_native_input_donors=donors,actual_source_seed_release_date_range=[min(x[0]for x in dates),max(x[0]for x in dates)],actual_source_dry_valves_shed_after_release_range=[min(x[1]for x in dates),max(x[1]for x in dates)],scope='Exact external closed original donor source geometry; real independent woody valve topology and fixed hinge targets; representative small seeds inside conservative original capsule interior. No native Blender or visual acceptance.' )
 results.append(row);print(slug, len(donors),row['actual_45_or_3_valves_per_donor'],row['representative_actual_seed_count_per_donor'],row['actual_source_seed_release_date_range'],row['actual_source_dry_valves_shed_after_release_range'],flush=True)
a.output.write_text(json.dumps(results,indent=2,sort_keys=True)+'\n');print('SEALED',sha(a.output),flush=True)
