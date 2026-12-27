"""Light actual static floor pocket audit with exact old source litter RNG.
No shape-date/wood/grass regeneration, no native or shader evaluation."""
import argparse,ast,collections,hashlib,importlib.util,json,math,pathlib,random,re,sys,types
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('z_proof',type=pathlib.Path);p.add_argument('vector_stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def astfunc(path):return {q.name:ast.dump(q,include_attributes=False)for q in ast.parse(path.read_text()).body if isinstance(q,ast.FunctionDef)}
old={p.name:sha(p)for p in sorted(a.base.glob('*.py'))};new={p.name:sha(p)for p in sorted(a.candidate.glob('*.py'))}
z=json.loads(a.z_proof.read_text());assert all(old[k]==v for k,v in z['source_sha256'].items())
assert [k for k in old if old[k]!=new[k]]==['author.py','rhododendron_forest_floor.py']
of=astfunc(a.base/'rhododendron_forest_floor.py');nf=astfunc(a.candidate/'rhododendron_forest_floor.py')
for k in ('rho_floor_blade_dimensions','rho_floor_blade_clear','adjust_rho_shade_rows','rho_floor_litter_clear','add_rho_moss_cushion','refine_rhododendron_forest_floor'):assert of[k]==nf[k]
stub=load('stub',a.vector_stub);V=stub.Vector;m=types.ModuleType('mathutils');m.Vector=V;sys.modules['mathutils']=m
sys.path.insert(0,str(a.candidate));from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade,root_cylinders,root_corridor_clear,litter_profile,litter_world,LITTER_THICKNESS
from rhododendron_forest_floor import rho_forest_floor_plan,rho_litter_footprint,rho_moss_footprint,rho_footprints_clear,rho_floor_litter_clear
import organs
cfg,axes,sites=graph('rhododendron-arboreum');H=cfg['adult_height_m'];R=cfg['canopy_radius'];b=cfg['base_radius'];terrain=RootTerrain(cfg,axes);grid=terrain.grid();points=[(x,y,terrain.height(x,y))for x in grid for y in grid];grade=MeshGrade(grid,points);cyl=root_cylinders(axes)
# Exact original author rng sequence: actual seed/meristem leaves consume
# source RNG; old grass/stone draws are advanced without creating geometry.
M={n:i for i,n in enumerate(n for n in re.findall(r'material\("([A-Za-z0-9_]+)"',(a.candidate/'author.py').read_text())if not(n.startswith('cam_bud_')or n.startswith('cam_leaf_')))}
rng=random.Random(cfg['seed']+503);TAU=2*math.pi;seed=organs.Geo();mer=organs.Geo();S0=.026
for k in range(3):organs.leaf(seed,True,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012,.006,.05+.10*k,rng,M,True)
for k in range(3):organs.leaf(mer,True,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045,.002,rng.uniform(.8,1.1),rng,M,True)
patches=[(rng.uniform(-H,H),rng.uniform(-H*.88,H*.75),rng.uniform(.12,.33)*H)for _ in range(42)]
for i in range(2400):
 a0=rng.random()*TAU
 if i<1900:
  cx,cy,pr=patches[i%len(patches)];r=pr*math.sqrt(rng.random());x=cx+r*math.cos(a0);y=cy+r*math.sin(a0)
 else:
  r=(.10+rng.random()**.66*1.33)*H;x=r*math.cos(a0);y=r*math.sin(a0)
 if math.hypot(x,y)<max(.30,b*1.8):continue
 for k in range(rng.randint(3,6)):
  rng.random();rng.uniform(.055,.138);rng.uniform(.004,.010);rng.uniform(-.026,.026);rng.uniform(-.026,.026);rng.choice(("grass_shadow","grass_shadow","grass_light","grass_dry"))
# local grass and woodland shade use independent RNG, not this source RNG.
for i in range(73):
 rng.random();rng.uniform(.12,.83);rng.uniform(.016,.061);rng.uniform(.6,1.35);rng.uniform(.35,.80)
old_litter=[]
for j in range(255):
 phi=rng.random()*TAU;r=(rng.random()**.52)*R*1.18;x=r*math.cos(phi);y=r*math.sin(phi)
 if r<b*1.4:continue
 th=rng.random()*TAU;L=rng.uniform(cfg['leaf_min']*.60,cfg['leaf_max']*.92);W=L*.31;curl=rng.uniform(.15,.40)*L;rng.choice(("litter_deep","litter_tan","litter_decay"))
 if terrain.root_influence(x,y)[0]<.46 and rho_floor_litter_clear(cfg,cyl,grade,x,y,th,L,W,curl):old_litter.append(rho_litter_footprint(x,y,th,L,W))
moss,litter=rho_forest_floor_plan(cfg,axes,grade,old_litter);assert moss and litter
occupied=list(old_litter);moss_top_min=1e9;moss_bottom_max=-1e9;moss_roots=0
for row in moss:
 fp=rho_moss_footprint(row);assert rho_footprints_clear(fp,occupied);occupied.append(fp)
 for q in row['bottom']:
  assert root_corridor_clear(q[0],q[1],cyl,.006);moss_bottom_max=max(moss_bottom_max,q[2]-grade.low(q[0],q[1]));moss_roots+=1
 for j in range(9):
  A=row['top'][j];B=row['top'][(j+1)%9];C=row['apex']
  for w in ((1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(.5,0,.5),(0,.5,.5),(1/3,1/3,1/3)):
   q=tuple(sum(x*y for x,y in zip((A[k],B[k],C[k]),w))for k in range(3));moss_top_min=min(moss_top_min,q[2]-grade.pair(q[0],q[1])[1])
   assert root_corridor_clear(q[0],q[1],cyl,.006);moss_roots+=1
litter_roots=0;mincontact=1e9;maxlift=0;maxmove=0;relocated=0
for row in litter:
 x,y,th,L,W,curl=(row[n]for n in ('x','y','theta','L','W','curl'));fp=rho_litter_footprint(x,y,th,L,W)
 assert rho_footprints_clear(fp,occupied);occupied.append(fp)
 maxmove=max(maxmove,row['local_reseat_m']);relocated+=row['local_reseat_m']>1e-12
 for i in range(13):
  for j in range(5):
   p0=litter_profile(L,W,curl,th,i/12,j/2-1);q=litter_world(grade,x,y,th,(p0[0],p0[1],p0[2]-LITTER_THICKNESS/2))
   assert root_corridor_clear(q[0],q[1],cyl,.003);litter_roots+=1
   # Confirm all actual blade projections inside conservative footprint.
   assert math.hypot(q[0]-fp[0],q[1]-fp[1])<fp[2]
   gap=q[2]-grade.low(q[0],q[1]);mincontact=min(mincontact,gap);maxlift=max(maxlift,gap)
assert moss_top_min>-.00015 and moss_bottom_max<-.0001 and mincontact>=-.000081 and maxmove<=.069000001
r={'source_only':True,'native_material_or_visual_acceptance':False,'no_shape_positions_called':True,'prior_z_static_floor_proof_sha256':sha(a.z_proof),'old_actual_litter_footprints_from_exact_source_rng':len(old_litter),'actual_new_moss_cushions':len(moss),'actual_new_litter_shells':len(litter),'actual_relocated_new_litter_shells':relocated,'max_local_reseat_m':maxmove,'all_new_footprints_disjoint_from_each_other_and_actual_old_litter':True,'actual_moss_root_samples':moss_roots,'actual_moss_min_top_clearance_m':moss_top_min,'actual_moss_max_basal_clearance_m':moss_bottom_max,'actual_litter_root_samples':litter_roots,'actual_litter_min_contact_m':mincontact,'actual_litter_max_lift_m':maxlift,'grass_source_functions_byte_equivalent_AST':True,'source_sha256':new}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('PASS actual old litter',len(old_litter),'moss',len(moss),'new litter',len(litter),'reseated',relocated,'complete nonoverlap',flush=True)
