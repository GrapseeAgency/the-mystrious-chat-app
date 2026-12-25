"""Independent pure-Python geometry audit; deliberately NOT a Blender test.
Uses only a restricted vector implementation of operations needed by organs.py,
to exercise geometry authoring before requesting a native slot.
"""
import sys,types,math,itertools,json,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE))
class Vector:
 def __init__(self,x):self.v=list(x.v if isinstance(x,Vector) else x)
 def __getitem__(self,i):return self.v[i]
 def __iter__(self):return iter(self.v)
 def __len__(self):return len(self.v)
 def __add__(self,b):return Vector(a+b for a,b in zip(self,b))
 def __sub__(self,b):return Vector(a-b for a,b in zip(self,b))
 def __mul__(self,b):return Vector(a*b for a in self)
 def __rmul__(self,b):return self*b
 def __truediv__(self,b):return self*(1/b)
 def __neg__(self):return self*-1
 def copy(self):return Vector(self)
 def lerp(self,other,t):return self*(1-t)+other*t
 @property
 def x(self):return self.v[0]
 @x.setter
 def x(self,v):self.v[0]=v
 @property
 def y(self):return self.v[1]
 @y.setter
 def y(self,v):self.v[1]=v
 @property
 def z(self):return self.v[2]
 @z.setter
 def z(self,v):self.v[2]=v
 @property
 def length(self):return math.sqrt(sum(a*a for a in self))
 def normalized(self):return self/self.length
 def dot(self,b):return sum(x*y for x,y in zip(self,b))
 def cross(self,b):
  x,y,z=self;u,v,w=b;return Vector((y*w-z*v,z*u-x*w,x*v-y*u))
module=types.ModuleType('mathutils');module.Vector=Vector;sys.modules['mathutils']=module
from plant_graph import SPECIES
from organs import foliage_geo,rho_truss,cam_flower,bud_geo,fruit_geo,pioneer_geo
class Mat:
 def __init__(self):self.ids={}
 def __getitem__(self,k):
  if k not in self.ids:self.ids[k]=len(self.ids)
  return self.ids[k]
def audit(g):
 assert len(g.f)==len(g.mi) and g.v and g.f
 assert all(len(v)==3 and all(math.isfinite(x) for x in v) for v in g.v)
 assert all(len(f)>=3 and all(0<=i<len(g.v) for i in f) and len(f)==len(set(f)) for f in g.f)
 deg=0;n=0
 for f in g.f:
  a=Vector(g.v[f[0]])
  for i,j in zip(f[1:],f[2:]):
   n+=1;b=Vector(g.v[i]);c=Vector(g.v[j]);deg+=int((b-a).cross(c-a).length<1e-15)
 return dict(vertices=len(g.v),polygons=len(g.f),fan_triangles=n,degenerate_fan_triangles=deg,extent_m=[max(v[k] for v in g.v)-min(v[k] for v in g.v) for k in range(3)])


from plant_graph import graph,validate,length_fraction,depth_fraction,dot,cross,norm,sub
from vascular_skin import Skin
from animation_plan import flower_schedule,flower_open_rows,scale_rows
from native_anatomy import shape_frames
def morph_audit(g):
 d=audit(g);assert d['degenerate_fan_triangles']==0 and len(g.folded_v)>0
 folded=[g.folded_v.get(i,v) for i,v in enumerate(g.v)]
 changed=[math.dist(v,w) for v,w in zip(g.v,folded)];assert max(changed)>.004
 assert all(len(q)==3 and all(math.isfinite(x) for x in q) for q in folded)
 assert len(folded)==len(g.v) and all(i in range(len(g.v)) for i in g.folded_v)
 # Same indexed shell positions, stable unmodified tissue vertices, no whole flower scale.
 actual_changed=sum(x>1e-7 for x in changed);assert 0<actual_changed<len(g.v)
 deg=[]
 for phase in (0,.5,1):
  q=[tuple(a+(b-a)*phase for a,b in zip(f,v)) for f,v in zip(folded,g.v)];n=bad=0;minarea=float('inf')
  for face in g.f:
   p=q[face[0]]
   for i,j in zip(face[1:],face[2:]):
    area=norm(cross(sub(q[i],p),sub(q[j],p)))/2;minarea=min(minarea,area);n+=1;bad+=area<1e-15
  deg.append(dict(open_fraction=phase,triangles=n,zero_area_triangles=bad,min_area_square_m=minarea))
 d.update(folded_position_attribute_vertices=len(g.folded_v),genuinely_moved_vertices=actual_changed,stable_tissue_vertices=len(g.v)-actual_changed,max_fold_displacement_m=max(changed),phase_geometry=deg);return d

def run(slug):
 cfg,axes,sites=graph(slug);rho=slug.startswith('rhodo');sk=Skin(cfg,axes,slug);previous=validate(slug)
 v=sk.positions(720);adult_area=[]
 for f in sk.faces:
  p=v[f[0]];adult_area.append(sum(norm(cross(sub(v[f[i]],p),sub(v[f[i+1]],p)))*.5 for i in range(1,len(f)-1)))
 assert min(adult_area)>1e-12
 root_state=[]
 for frame in (1,85,365,720):
  q=sk.positions(frame);root_rows=[]
  for i in sk.plans:
   if axes[i].kind!='root':continue
   last=[q[j][2] for j,d in enumerate(sk.descriptors) if d[0]==i and d[1]==len(sk.plans[i]['us'])-1]
   if frame in (1,365,720):assert max(last)<.004
   root_rows.append(dict(axis=i,terminal_ring_top_z_m=max(last)))
  root_state.append(dict(frame=frame,root_terminal_rings=root_rows,whole_height_m=max(x[2] for x in q)))
 M=Mat();prototypes=[]
 for i in range(8):
  g=rho_truss(cfg,i,M) if rho else cam_flower(cfg,i,M);r=morph_audit(g);r['variant']=i;prototypes.append(r)
  assert all(x['zero_area_triangles']==0 for x in r['phase_geometry'])
 flowers=[s for s in sites if s['flower']];sch=[flower_schedule(s,rho) for s in flowers]
 for s in flowers:
  a,b,c,d,e,_=flower_schedule(s,rho);assert a+10<b<c<d and d+11<e
  rows=flower_open_rows(s,rho);assert all(0<=x<=1 for f,x in rows) and len(rows)>20
 return dict(species=cfg['taxon'],source_graph=previous,wood_skin=sk.proof,minimum_adult_face_area_square_m=min(adult_area),root_contact_states=root_state,cambial_native_shape_frames_preview=shape_frames(),flower_instances=len(flowers),distinct_bloom_schedules=len(set(sch)),actual_open_close_prototypes=prototypes,scope='Actual pure source vertex/topology and timing geometry with restricted vector arithmetic only; native Blender modifier/shape/readback/render not run.')
if __name__=='__main__':
 files=('legacy_plant_graph.py','plant_graph.py','vascular_skin.py','native_anatomy.py','animation_plan.py','organs.py','author.py','verify_native.py','audit_v2_anatomy_and_corolla.py')
 print(json.dumps(dict(scope='Pure source audit only, native execution false',native_launched=False,source_pins={n:hashlib.sha256((BASE/n).read_bytes()).hexdigest() for n in files},species=[run(k) for k in SPECIES]),indent=2))
