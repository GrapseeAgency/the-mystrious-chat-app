"""Independent source visible root-and-collar faces sampled against actual
original triangulated terrain. Retain all current mature topology. No
Blender, post-subdivision pixel or real render claim."""
import argparse,sys,json,math,importlib.util
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--previous',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--species',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
sys.path.insert(0,str(a.previous.resolve()))
from plant_graph import graph,depth_fraction
from vascular_skin_final import Skin as Prior
from root_refinement import RootTerrain
from surface_floor import MeshGrade
spec=importlib.util.spec_from_file_location('new_collar_skin',a.candidate/'vascular_skin_final.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
c,axes,sites=graph(a.species);old=Prior(c,axes,a.species);new=g.Skin(c,axes,a.species);assert old.descriptors==new.descriptors and old.faces==new.faces and old.proof==new.proof
roots={x.id for x in axes if x.kind=='root'};use=roots|{0};idx=[i for i,x in enumerate(old.descriptors)if x[0] in use];mp={j:k for k,j in enumerate(idx)}
faces=[(axis,tuple(mp[j] for j in f))for axis,f in zip(old.face_axis,old.faces)if axis in roots and all(j in mp for j in f)]
desc=[old.descriptors[i]for i in idx]
for k in old,new:k.plans={i:p for i,p in k.plans.items()if i in use};k.descriptors=desc
terrain=RootTerrain(c,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
def poly_samples(v):
 for i in range(1,len(v)-1):
  x,y,z=v[0],v[i],v[i+1];N=8
  for n in range(N+1):
   for m in range(N-n+1):
    yield tuple(x[k]*(1-(n+m)/N)+y[k]*n/N+z[k]*m/N for k in range(3))
def metrics(s,frame):
 v=s.positions(frame);pts=0;max_r=0.;max_z=-1e9;seen=set();bridge_visible=0;visible_total=0;first=[]
 for axis,face in faces:
  bridge=any(desc[i][0]==0 for i in face)
  for q in poly_samples([v[i]for i in face]):
   dz=q[2]-grade.pair(q[0],q[1])[1];pts+=1;max_z=max(max_z,dz)
   if dz>.0001:
    max_r=max(max_r,math.hypot(q[0],q[1]));visible_total+=1;seen.add(axis)
    if bridge:bridge_visible+=1
 for i in roots:
  q=[v[j]for j,(ii,k,z)in enumerate(desc)if ii==i and k==0]
  first.extend(math.hypot(x[0],x[1])for x in q)
 terminal=[]
 for i in roots:
  last=len(s.plans[i]['us'])-1
  terminal.extend(v[j][2]-grade.low(v[j][0],v[j][1])for j,(ii,k,z)in enumerate(desc)if ii==i and k==last)
 return dict(sampled_face_points=pts,actual_visible_root_and_collar_sample_count=visible_total,actual_visible_bridge_sample_count=bridge_visible,actual_visible_face_max_radius_m=max_r,actual_visible_face_max_crest_m=max_z,actual_first_root_ring_max_radius_m=max(first),actual_terminal_ring_max_gap_m=max(terminal),positive_root_axes=len(seen))
rows=[]
for f in (1,36,65,85,100,115,140,160,180,205,235,263,365,720):
 x=metrics(old,f);y=metrics(new,f);assert y['actual_terminal_ring_max_gap_m']<0
 if f>=263:assert old.positions(f)==new.positions(f) and x==y
 rows.append(dict(frame=f,actual_bole_radius_m=c['base_radius']*depth_fraction(axes[0],f),prior=x,candidate=y));print(f,'visible radius',round(x['actual_visible_face_max_radius_m'],4),round(y['actual_visible_face_max_radius_m'],4),'root first ring',round(x['actual_first_root_ring_max_radius_m'],4),round(y['actual_first_root_ring_max_radius_m'],4),'tip',round(y['actual_terminal_ring_max_gap_m'],4),flush=True)
a.output.write_text(json.dumps(dict(species=a.species,root_face_source_samples=rows,topology_exact=True,adult_root_and_trunk_coordinates_exact_from_f263=True,scope='Actual source raw face samples versus conservative original grade, no native subdivision or visual claim.'),indent=2,sort_keys=True)+'\n')
