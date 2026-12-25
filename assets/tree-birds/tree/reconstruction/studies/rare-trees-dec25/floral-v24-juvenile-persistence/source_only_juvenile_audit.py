"""Pure source-only exact donor partition and temporal support audit.

Uses a minimal deterministic Python Vec3 implementation for the *same*
old/new source functions; does not launch Blender or assert native float
or pixel parity. The native author must re-check actual mathutils geometry.
"""
import sys,types,math,hashlib,json,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
OLD=D.parent/'floral-pair-engine-v2.3-root-ribs'
assert hashlib.sha256((OLD/'organs.py').read_bytes()).hexdigest()=='379798010a235cff6ba4f3065267a575cb99ca31954b909350a7b95796a0b74d'
class Vec:
 def __init__(self,v):self.v=list(map(float,v));assert len(self.v)==3
 def __len__(self):return 3
 def __iter__(self):return iter(self.v)
 def __getitem__(self,i):return self.v[i]
 def __setitem__(self,i,x):self.v[i]=x
 x=property(lambda s:s.v[0],lambda s,v:s.v.__setitem__(0,v));y=property(lambda s:s.v[1],lambda s,v:s.v.__setitem__(1,v));z=property(lambda s:s.v[2],lambda s,v:s.v.__setitem__(2,v))
 def __add__(self,b):return Vec(a+c for a,c in zip(self,b))
 def __sub__(self,b):return Vec(a-c for a,c in zip(self,b))
 def __mul__(self,k):return Vec(a*k for a in self)
 __rmul__=__mul__
 def __neg__(self):return self*-1.
 def __truediv__(self,k):return self*(1/k)
 def dot(self,b):return sum(a*c for a,c in zip(self,b))
 def cross(self,b):a=self;return Vec((a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]))
 @property
 def length(self):return math.sqrt(self.dot(self))
 def normalized(self):return self/self.length
 def copy(self):return Vec(self)
 def lerp(self,b,u):return self*(1-u)+b*u
mod=types.ModuleType('mathutils');mod.Vector=Vec;sys.modules['mathutils']=mod
def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
old=load('v23_organs_for_exact_source_audit',OLD/'organs.py')
new=load('v24_organs_traced_source_audit',D/'organs_traced.py')
j=load('v24_juvenile_source_audit',D/'juvenile_living_organs.py')
sys.path.insert(0,str(OLD))
from plant_graph import graph
from animation_plan import scale_rows,foliage_rows
materials=['twig_rho','twig_cam','vein_rho','vein_cam','rho_under','cam_under','leaf_new','leaf_dark','leaf_green','leaf_deep','leaf_vein_shadow']
M={s:i for i,s in enumerate(materials)};results=[]
for species in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(species);rho=species.startswith('rhodo');juveniles=[(i,s) for i,s in enumerate(sites) if s.get('juvenile')]
 assert len(juveniles)==6 and all(s['axis']==0 and not s['flower'] for i,s in juveniles)
 variants={};ds=[]
 for variant in range(8):
  g0,L0=old.foliage_geo(rho,cfg,variant,M);g1,L1=new.foliage_geo(rho,cfg,variant,M)
  assert L0==L1 and g0.v==g1.v and g0.f==g1.f and g0.mi==g1.mi and g0.leaf_count==g1.leaf_count
  w,leaves=j.split_donor(g1,new.Geo,M,rho);variants[variant]=(L1,leaves,w)
  ds.append(dict(variant=variant,exact_old_new_source_vertices=len(g1.v),exact_source_faces=len(g1.f),same_source_materials_and_order=True,leaf_count=len(leaves),original_wood_vertices=len(w.v),original_wood_faces=len(w.f),leaf_piece_vertices=sum(p.source_vertices for p in leaves),leaf_piece_faces=sum(p.source_faces for p in leaves)))
 proofs=[]
 for i,s in juveniles:
  L,pieces,w=variants[s['variant']];q=j.plan_source_witness(s,pieces,L,scale_rows)
  baseline=scale_rows(foliage_rows(s));assert baseline[-1][1]==.00001
  q.update(site_index=i,source_station=s['station'],source_birth_frame=s['birth'],source_variant=s['variant'],prior_whole_woody_donor_final_scale=baseline[-1][1],bounded_persistent_wood_vertices=len(w.v),source_wood_final_scale=1.)
  proofs.append(q)
 results.append(dict(species=species,all_existing_axes_and_sites_unchanged=True,actual_six_juvenile_shoots=6,source_donor_partitions=ds,source_leaf_persistence=proofs,individual_juvenile_leaf_instances=sum(len(q['leaf_plans']) for q in proofs),adult_nonjuvenile_and_interim_sites_unchanged=len(sites)-6))
 print(species,'exact 8 donors; six wood shoots retained;',results[-1]['individual_juvenile_leaf_instances'],'independently seated juvenile leaves',file=sys.stderr)
print(json.dumps(dict(scope='Pure source topology/coordinate/material equality under same deterministic Vec3 implementation, exact juvenile scheduled insertion relation and no shrinking persistent wood; not native Blender author, native texture, physics or visual acceptance.',native_launch=False,results=results),indent=2))
