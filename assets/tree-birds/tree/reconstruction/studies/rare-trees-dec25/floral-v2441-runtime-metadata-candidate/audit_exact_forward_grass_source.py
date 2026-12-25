"""Source-only native floats audit of V243/V244 same-population grass.
Replay exact original source seed and actual author blade construction, store
the vertices at Blender mesh float32 precision, then apply current independent
inverse verifier formula. No native scene opened or rendered. Pure float32
Vector adapter specifies rounding; not a claim of successful stock Blender.
"""
import ast,hashlib,json,math,random,struct,sys,types
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;JUV=ROOT/'floral-v24-juvenile-persistence';OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';FLOOR=ROOT/'floral-v243-branch-flush-bark-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=JUV/'source_only_juvenile_audit.py';assert sha(p)=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60'
a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);Vec=scope['Vec'];m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for p in (OLD,JUV,FLOOR):sys.path.insert(0,str(p))
from plant_graph import graph
from root_refinement import RootTerrain
from surface_floor import MeshGrade,grass_vertices,add_curved_local_grass
from floor_continuation import add_existing_near_floor_blade
from organs_traced import Geo,tube,ellipsoid,leaf
NEW=ROOT/'floral-v2441-runtime-metadata-candidate';sys.path.insert(0,str(NEW))
import ground_blade_forward_v2441 as FW
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
class FVec:
 def __init__(self,v):self.v=tuple(f32(x) for x in v)
 def __iter__(self):return iter(self.v)
 def __getitem__(self,i):return self.v[i]
 x=property(lambda s:s.v[0]);y=property(lambda s:s.v[1]);z=property(lambda s:s.v[2])
 def __add__(self,b):return FVec(a+c for a,c in zip(self,b))
 def __sub__(self,b):return FVec(a-c for a,c in zip(self,b))
 def __mul__(self,k):return FVec(x*f32(k) for x in self)
 __rmul__=__mul__
 def __truediv__(self,k):return FVec(x/f32(k)for x in self)
 @property
 def length(self):return f32(math.sqrt(sum(x*x for x in self)))
M={x:i for i,x in enumerate(('twig_rho','twig_cam','vein_rho','vein_cam','rho_under','cam_under','leaf_new','leaf_dark','leaf_green','leaf_deep','leaf_vein_shadow','sepal','grass_shadow','grass_light','grass_dry'))}
FW.Vector=FVec
result=[]
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(slug);rho=slug.startswith('rho');rng=random.Random(cfg['seed']+503);H=cfg['adult_height_m'];base=cfg['base_radius'];terrain=RootTerrain(cfg,axes);gt=terrain.grid();grade=MeshGrade(gt,[(x,y,terrain.height(x,y))for x in gt for y in gt]);native_grade=MeshGrade(gt,[(f32(x),f32(y),f32(terrain.height(x,y)))for x in gt for y in gt])
 # Exactly same seed consumption before field grass, with no native execution.
 g=Geo();S0=.026;tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_rho'if rho else'twig_cam'],7)
 for k in range(3):leaf(g,rho,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.012 if rho else .022,.006,.05+.10*k,rng,M,True)
 g=Geo();ellipsoid(g,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
 for k in range(3):leaf(g,rho,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.0045 if rho else .007,.002,rng.uniform(.8,1.1),rng,M,True)
 grass=Geo();rows=[];count=0;curved=0;local_count=0
 patches=[(rng.uniform(-H,H),rng.uniform(-H*.88,H*.75),rng.uniform(.12,.33)*H)for _ in range(42)]
 def add_existing(px,py,phi,L,w,mat):
  global count,curved
  count+=1;start=len(grass.v)
  near=add_existing_near_floor_blade(grass,FVec,terrain,grade,H,base,px,py,phi,L,w,mat)
  curved+=near;rows.append((count,start,len(grass.v),near,px,py,phi,L,w))
 for i in range(2400):
  a=rng.random()*math.tau
  if i<1900:
   cx,cy,pr=patches[i%len(patches)];r=pr*math.sqrt(rng.random());x=cx+r*math.cos(a);y=cy+r*math.sin(a)
  else:r=(.10+rng.random()**.66*1.33)*H;x=r*math.cos(a);y=r*math.sin(a)
  if math.hypot(x,y)<max(.30,base*1.8):continue
  for k in range(rng.randint(3,6)):
   phi=rng.random()*math.tau;L=rng.uniform(.055,.138)*(1 if rho else .80);w=rng.uniform(.004,.010);px=x+rng.uniform(-.026,.026);py=y+rng.uniform(-.026,.026);mat=M[rng.choice(('grass_shadow','grass_shadow','grass_light','grass_dry'))]
   add_existing(px,py,phi,L,w,mat)
 local=random.Random(cfg['seed']+39471)
 for i in range(130):
  phi=local.random()*math.tau;r=base*local.uniform(2.0,5.4);x=r*math.cos(phi);y=r*math.sin(phi)
  if not terrain.undergrowth_mask(x,y):continue
  amount=local.randint(2,4)
  for k in range(amount):
   theta=local.random()*math.tau;L=base*local.uniform(.13,.44);w=base*local.uniform(.012,.036);px=x+local.uniform(-.018,.018);py=y+local.uniform(-.018,.018);mat=M[local.choice(('grass_shadow','grass_shadow','grass_dry','grass_light'))]
   if terrain.undergrowth_mask(px,py):
    start=len(grass.v);add_curved_local_grass(grass,px,py,grade.low(px,py)-.00008,theta,L,w,mat);local_count+=1;rows.append((-local_count,start,len(grass.v),True,px,py,theta,L,w))
 assert count==(10702 if rho else 10663) and local_count==(228 if rho else 255)
 # Reconstruct independently through the exact new forward verifier helper.
 material_labels=[types.SimpleNamespace(name=n)for n,i in sorted(M.items(),key=lambda z:z[1])]
 alt,ids,meta,actual_field,actual_near,actual_local=FW.forward_ground_source(cfg,slug,terrain,gt,material_labels)
 assert actual_field==count and actual_near==curved and actual_local==local_count
 exact_ids=[i for i,a,b,*_ in rows for j in range(a,b)]
 assert ids==exact_ids and alt.f==grass.f and alt.mi==grass.mi and alt.v==grass.v
 assert [tuple(f32(x)for x in v)for v in alt.v]==[tuple(f32(x)for x in v)for v in grass.v]
 assert all(meta[i]['first']==a and meta[i]['count']==b-a and meta[i]['near']==near and meta[i]['source_base']==(px,py)and meta[i]['source_phi']==angle and meta[i]['source_length']==L and meta[i]['source_width']==w for i,a,b,near,px,py,angle,L,w in rows)
 fails=[];maxerr=0.;maxbase=0.;worst=0.;largest=None
 for i,a,b,near,px,py,angle,L,w in rows:
  pts=[FVec(p)for p in grass.v[a:b]];p=(pts[0]+pts[1])*.5;wide=pts[0]-pts[1];radial=math.hypot(p.x,p.y)
  phi=(math.atan2(wide.y,wide.x)-math.pi/2)%math.tau
  if near:
   z=native_grade.low(p.x,p.y)-.00008;ww=wide.length/.86;LL=(pts[-1].z-p.z)/.78
   rr,tip=grass_vertices(p.x,p.y,p.z,phi,LL,ww);expected=[q for row in rr for q in row]+[tip]
  else:
   z=terrain.height(p.x,p.y);ww=wide.length;LL=(pts[-1].z-p.z)/.9;e=FVec((math.cos(phi),math.sin(phi),0));perp=FVec((-e.y,e.x,0))
   expected=[p+perp*ww/2,p-perp*ww/2,p+e*LL*.19+FVec((0,0,LL*.58))+perp*ww*.38,p+e*LL*.19+FVec((0,0,LL*.58))-perp*ww*.38,p+e*LL*.51+FVec((0,0,LL*.9))]
  err=max(math.dist(tuple(v),tuple(q))for v,q in zip(pts,expected));be=abs(p.z-z)
  row=dict(blade_id=i,near=near,source_base_m=(px,py),source_phi_rad=angle,native_inverse_phi_rad=phi,source_width_m=w,source_length_m=L,geometry_error_m=err,source_ground_error_m=be)
  if err>maxerr:maxerr=err;largest=row
  maxbase=max(maxbase,be)
  if err>=8e-6 or be>=5e-6:fails.append(row)
 out=dict(species=slug,source_old_field_blades=count,source_existing_near_curved=curved,source_old_local_curved=local_count,source_total_grass=len(rows),exact_forward_source_vertices=len(alt.v),exact_forward_source_faces=len(alt.f),exact_forward_source_topology_source_parameters_and_materials=True,exact_forward_source_float32_coordinates=True,strict_existing_inverse_geometry_threshold_m=8e-6,strict_existing_base_grade_threshold_m=5e-6,simulated_float32_inverse_geometry_max_error_m=maxerr,simulated_float32_inverse_grade_max_error_m=maxbase,predicted_strict_inverse_failure_count=len(fails),worst=largest,first_10_predicted_failures=fails[:10])
 result.append(out);print(slug,len(rows),curved,'failures',len(fails),'maxerr',maxerr,'maxbase',maxbase,file=sys.stderr)
print(json.dumps(dict(scope='Pure deterministic existing source replay, Blender float32 storage/Vector approximation and current strict inverse verifier. No native Blender launch, geometry writes, native output or visual claim.',source_floor_sha256=sha(FLOOR/'floor_continuation.py'),source_current_verifier_sha256=sha(ROOT/'floral-v243-integrated-candidate/verify_material_floor_v243.py'),source_new_exact_forward_helper_sha256=sha(NEW/'ground_blade_forward_v2441.py'),species=result),indent=2))
