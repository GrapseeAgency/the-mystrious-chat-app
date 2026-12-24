"""Independent pure-Python geometry audit; deliberately NOT a Blender test.
Uses only a restricted vector implementation of operations needed by organs.py,
to exercise geometry authoring before requesting a native slot.
"""
import sys,types,math,itertools,json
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

from plant_graph import graph
from organs import RHO_ADULT_SPRAY_ENVELOPE_M
slug="rhododendron-arboreum";cfg,axes,sites=graph(slug);M=Mat();res=[];counts=[]
for j in range(8):
 g,S=foliage_geo(True,cfg,j,M);d=audit(g);reach=max(Vector(v).length for v in g.v);assert reach<RHO_ADULT_SPRAY_ENVELOPE_M-.035 and d['degenerate_fan_triangles']==0
 d.update(variant=j,actual_leaf_blades=g.leaf_count,radial_reach_m=reach);counts.append(g.leaf_count);res.append(d)
mature=sum(counts[x['variant']] for x in sites if not x.get('interim') and not x.get('juvenile'));assert mature>50000
print(json.dumps(dict(scope="Restricted pure Python vector mesh input audit; not native or visual evidence",prototype_leaf_counts=counts,mature_leaf_geometry_instances=mature,declared_conservative_reach_m=RHO_ADULT_SPRAY_ENVELOPE_M,results=res),indent=2))
