"""Representative actual source donor faces, exact source abscission dates,
continuous last pose, and actual source soil seat checks. Native evaluated
world transform captured by candidate author only; this is source anatomy
and deterministic geometric terrain check, not native execution."""
import argparse,sys,hashlib,json,math,re,importlib.util,types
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
from organs import adult_annual_foliage_geo, local_anthesis_donor, detached_original_member_geo
from root_refinement import RootTerrain
from surface_floor import MeshGrade,root_cylinders,root_corridor_clear,flight_center,seated_shell_height,shell_grade_min
from animation_plan import representative_seasonal_members,member_detachment_date,evaluated_scalar_rows,foliage_turnover_rows,flower_senescence_rows,flower_open_rows
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.engine/'author.py').read_text()))}
def unit(v):
 v=np.array(v);return v/np.linalg.norm(v)
def rodrigues(a,b):
 a=unit(a);b=unit(b);v=np.cross(a,b);c=float(np.dot(a,b))
 if c<-.999999:return np.diag([1.,-1.,-1.])
 z=np.array([[0.,-v[2],v[1]],[v[2],0.,-v[0]],[-v[1],v[0],0.]])
 return np.eye(3)+z+z@z/(1+c)
def qz(theta):
 return np.array([[math.cos(theta),-math.sin(theta),0.],[math.sin(theta),math.cos(theta),0.],[0.,0.,1.]])
results=[]
for slug in ('rhododendron-arboreum','camellia-japonica'):
 c,axes,sites=graph(slug);rho=slug.startswith('rho');leaves,flowers=representative_seasonal_members(sites,rho,8)
 terrain=RootTerrain(c,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);cyl=root_cylinders(axes)
 fol=[];bloom=[];Ls=[]
 for j in range(8):
  g,L=adult_annual_foliage_geo(rho,c,j,M);fol.append(g);Ls.append(L);bloom.append(local_anthesis_donor(c,j,rho,M))
 witnesses=[]
 for kind,ids,donors in [('leaf',leaves,fol),('corolla',flowers,bloom)]:
  for sid in ids:
   s=sites[sid];variant=s['variant'];g=donors[variant];member=0;inds,base,threshold=g.senescence_members[member]
   assert threshold==min(t for _,_,t in g.senescence_members)
   clock=foliage_turnover_rows(s,rho)if kind=='leaf'else flower_senescence_rows(s,rho)
   drop=member_detachment_date(clock,threshold);last=evaluated_scalar_rows(clock,drop-1);following=evaluated_scalar_rows(clock,drop)
   assert last<=threshold<following
   if kind=='corolla':assert evaluated_scalar_rows(flower_open_rows(s,rho),drop-1)==1.
   d,pivot,selected,thr=detached_original_member_geo(g,member,last)
   assert selected==inds and pivot==base and threshold==thr
   expected=[(tuple(g.v[i][k]+(g.senescence_fields[i][0][k]-g.v[i][k])*min(1,last/threshold)-pivot[k] for k in range(3))) for i in selected]
   assert max(math.dist(x,y)for x,y in zip(expected,d.v))<1e-12
   mapping={x:j for j,x in enumerate(inds)};expected_faces=[(tuple(mapping[x]for x in f),mi)for f,mi in zip(g.f,g.mi)if all(x in mapping for x in f)];assert list(zip(d.f,d.mi))==expected_faces
   # Representative source world frame without native animated wind/actor
   # transform; actual author obtains true evaluated matrix and verifies.
   T=rodrigues((0,0,1),s['tangent']);worldbase=np.array(s['point'])+T@np.array(pivot)
   if kind=='corolla':worldbase+=T@np.array((0,0,Ls[variant] if rho else Ls[variant]*.9))
   sample=np.array(d.v);centroid=sample.mean(axis=0);_,_,vh=np.linalg.svd(sample-centroid,full_matrices=False);normal=vh[-1]
   if normal[2]<0:normal=-normal
   yaw=(sid*2.399963229728653)%math.tau;end=qz(yaw)@rodrigues(normal,(0,0,1));rotated=sample@end.T;landing=None
   for k in range(24):
    angle=yaw+k*2.399963229728653;dist=.18+.025*k+min(.40,worldbase[2]*.08);x=worldbase[0]+dist*math.cos(angle);y=worldbase[1]+dist*math.sin(angle)
    if math.hypot(x,y)<c['base_radius']*1.6:continue
    if not all(root_corridor_clear(x+p[0],y+p[1],cyl,.004)for p in rotated):continue
    landing=(x,y,seated_shell_height(grade,(x,y),rotated));break
   assert landing is not None
   contact=shell_grade_min(grade,landing,rotated);assert .00010<=contact<=.00020
   assert math.dist(flight_center(tuple(worldbase),landing,0,yaw,.1),tuple(worldbase))<1e-12
   assert math.dist(flight_center(tuple(worldbase),landing,1,yaw,.1),landing)<1e-12
   witnesses.append(dict(kind=kind,actual_source_site_id=sid,donor_variant=variant,exact_member_index=0,actual_source_release_frame=drop,last_attached_progress=last,following_progress=following,actual_selected_threshold=threshold,original_selected_leaf_or_corolla_vertices=len(inds),original_selected_faces=len(d.f),actual_original_face_material_subset_exact=True,actual_analytic_last_attached_geometry_exact=True,source_terrain_contact_m=contact,source_landing=landing))
 assert len(witnesses)==16
 row=dict(species=slug,actual_source_representative_members=witnesses,actual_source_original_member_counts=dict(leaf=len(leaves),corolla=len(flowers)),actual_all_16_source_seat_checks_pass=True,scope='True actual source mesh member subset, source release clock and deterministic original grade seat. Native evaluated actual world-pose capture and complete flight keys remain unexecuted.')
 results.append(row);print(slug,len(witnesses),'source release dates',[(x['kind'],x['actual_source_release_frame'],x['original_selected_leaf_or_corolla_vertices'])for x in witnesses],flush=True)
a.output.write_text(json.dumps(results,indent=2,sort_keys=True)+'\n');print('SEALED',sha(a.output),flush=True)
