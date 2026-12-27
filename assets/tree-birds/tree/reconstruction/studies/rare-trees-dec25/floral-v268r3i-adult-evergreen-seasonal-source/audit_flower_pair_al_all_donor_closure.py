"""Actual original/new donor comparison for all eight variants/species.
All eight mathematical stem center paths, no whole tree shape dates/native."""
import argparse,hashlib,json,pathlib,sys,math,importlib.util,types,re
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
oldpins={p.name:h(p)for p in sorted(a.base.glob('*.py'))};newpins={p.name:h(p)for p in sorted(a.candidate.glob('*.py'))}
assert [n for n in oldpins if oldpins[n]!=newpins[n]]==['author.py','organs.py'];assert set(newpins)-set(oldpins)=={'leafy_shoot_transition.py'}
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
stub=load('stub',a.stub);m=types.ModuleType('mathutils');m.Vector=stub.Vector;sys.modules['mathutils']=m
sys.path.insert(0,str(a.candidate))
old=load('old_organs',a.base/'organs.py');new=load('new_organs',a.candidate/'organs.py')
from leafy_shoot_transition import mature_shoot_path,shoot_seat
from legacy_plant_graph import SPECIES
M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text()))}
rows=[];mathpaths=[]
for rho,slug in ((False,'camellia-japonica'),(True,'rhododendron-arboreum')):
 cfg=SPECIES[slug]
 for j in range(8):
  S,path=mature_shoot_path(rho,cfg,j);assert path[0]==(0.,0.,0.)and path[-1]==(0.,0.,S)
  assert shoot_seat(path,S if rho else .90*S)==(0.,0.,S if rho else .90*S)
  maxbend=max(math.hypot(p[0],p[1])for p in path);assert .002<maxbend<.008
  mathpaths.append([slug,j,S,maxbend])
 for j in range(8):
  g0,L=old.adult_annual_foliage_geo(rho,cfg,j,M);g1,S=new.adult_annual_foliage_geo(rho,cfg,j,M);path=mature_shoot_path(rho,cfg,j)[1]
  assert L==S and g0.f==g1.f and g0.mi==g1.mi and g0.leaf_count==g1.leaf_count
  assert [q[:2]for q in g0.leaf_pivots]==[q[:2]for q in g1.leaf_pivots]
  assert all(r0[0]==r1[0] and r0[2]==r1[2]for r0,r1 in zip(g0.senescence_members,g1.senescence_members))
  assert [q[1:]for q in g0.senescence_fields]==[q[1:]for q in g1.senescence_fields]
  err=0.;seaterr=0.;maxmove=0.;stemerr=0.;metricerr=0.
  for k,p0 in enumerate(path):
   q=tuple(sum(g1.v[8*k+i][j]for i in range(8))/8 for j in range(3));stemerr=max(stemerr,math.dist(p0,q))
  for (lo,hi,b0),(_,_,b1) in zip(g0.leaf_pivots,g1.leaf_pivots):
   seaterr=max(seaterr,math.dist(b1,shoot_seat(path,b0[2])));delta=tuple(y-x for x,y in zip(b0,b1));maxmove=max(maxmove,math.dist(b0,b1))
   for k in range(lo,hi):err=max(err,math.dist(g1.v[k],tuple(g0.v[k][i]+delta[i]for i in range(3))))
  second=shoot_seat(path,S*.975);second_offset=math.hypot(second[0],second[1]);assert second_offset<.0003
  if rho:
   assert set(g0.rho_mature_leaf_frames)==set(g1.rho_mature_leaf_frames)
   for k,(x,y,z,l,w,base) in g0.rho_mature_leaf_frames.items():
    X,Y,Z,L0,W0,B=g1.rho_mature_leaf_frames[k];assert math.dist(x,X)<1.e-12 and math.dist(y,Y)<1.e-12 and math.dist(z,Z)<1.e-12 and l==L0 and w==W0
    delta=tuple(B[i]-base[i]for i in range(3));assert math.dist(g1.v[k],tuple(g0.v[k][i]+delta[i]for i in range(3)))<1.e-12
  # Source metric leaf surface coordinates and UV remain unchanged under
  # pure translation; all forty-plus vascular and blade components remain.
  for name in ('rho_mature_leaf_metres','rho_mature_leaf_uv','cam_leaf_metres','cam_leaf_uv'):
   x=getattr(g0,name);y=getattr(g1,name);assert set(x)==set(y)
   for k in x:metricerr=max(metricerr,math.dist(x[k],y[k]))
  q0,T=old.foliage_geo(rho,cfg,j,M,True);q1,U=new.foliage_geo(rho,cfg,j,M,True)
  assert T==U and q0.f==q1.f and q0.mi==q1.mi and [q[:2]for q in q0.leaf_pivots]==[q[:2]for q in q1.leaf_pivots]
  renewerr=0.
  for (lo,hi,b0),(_,_,b1) in zip(q0.leaf_pivots,q1.leaf_pivots):
   assert math.dist(b1,shoot_seat(path,b0[2]))<1.e-12
   delta=tuple(y-x for x,y in zip(b0,b1))
   for k in range(lo,hi):renewerr=max(renewerr,math.dist(q1.v[k],tuple(q0.v[k][i]+delta[i]for i in range(3))))
  assert max(err,seaterr,stemerr,metricerr,renewerr)<1.e-10
  assert len(g1.shoot_tissue_fraction)==(32+(g1.leaf_count-len(g1.leaf_pivots)>0)*32*(1 if j%2==0 else 2) if rho else 32)
  rows.append({'species':slug,'variant':j,'actual_primary_leaves':len(g1.leaf_pivots),'actual_total_leaves':g1.leaf_count,'actual_wood_field_vertices':len(g1.shoot_tissue_fraction),'second_year_original_stem_seat_radial_offset_m':second_offset,'max_leaf_seat_move_m':maxmove,'max_primary_leaf_rigid_translation_error_m':err,'max_leaf_seat_centerline_error_m':seaterr,'max_stem_ring_center_error_m':stemerr,'max_actual_leaf_metric_error_m':metricerr,'max_renewal_rigid_translation_error_m':renewerr})
  print(rows[-1],flush=True)
r={'source_only':True,'native_or_full_collision_acceptance':False,'actual_full_donor_comparison_variants':rows,'all_16_mathematical_stem_paths':mathpaths,'original_global_clocks_exact':True,'source_sha256':newpins}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
