"""Species-neutral true one-level Catmull--Clark tissue-seat correction.

The old source used raw cage triangles; physical native bark has exactly
one Catmull--Clark level. Retain the original node, its angular/axial source
coordinates, all body skin geometry and leaf biology. Evaluate independent
local sparse subdivision stencils and seat the physical petiole just inside
the *smoothed* source face. Both legal quad tessellation diagonals are
checked; no assumed constant larger inset or arbitrary movement of a node.
No bpy, Blender process, source write, or renderer here.
"""
import math,bisect,collections
from plant_graph import add,sub,mul,cross,dot,norm,unit
from apical_node_plan import seat_from_shape as cage_seat
# Tissue insertion in metres. Starts at 0.30mm: fine emerging petioles stay
# outside the bark envelope; modest additional depth as thickening advances.
MIN_DEPTH=.00010
MAX_DEPTH=.018
def avg(rows):
 rows=list(rows);w=1/len(rows)
 return tuple(sum(p[j]for p in rows)*w for j in range(3))
def combine(parts):
 d=collections.defaultdict(float)
 for q,w in parts:
  for v,c in q.items():d[v]+=w*c
 assert abs(sum(d.values())-1)<1e-9
 return dict(sorted(d.items()))
def point(stencil,shape):
 return tuple(sum(shape[i][j]*w for i,w in stencil.items())for j in range(3))
def estimate(a,b,u):return tuple(a[j]*(1-u)+b[j]*u for j in range(3))
def ray_tri(p,d,a,b,c):
 e=sub(b,a);f=sub(c,a);h=cross(d,f);den=dot(e,h)
 if abs(den)<1e-14:return None
 inv=1/den;s=sub(p,a);u=dot(s,h)*inv;q=cross(s,e);v=dot(d,q)*inv;w=dot(f,q)*inv
 if min(u,v,1-u-v)<-1e-8:return None
 return w
def ray_quad(p,d,q,diag):
 tri=((0,1,2),(0,2,3))if diag==0 else((0,1,3),(1,2,3))
 v=[ray_tri(p,d,*(q[i]for i in t))for t in tri]
 return [f for f in v if f is not None]
def projected_parameter(node):
 f=node['trunk_face_indices'];ix=node['triangle_indices'];wt=node['barycentric_weights'];UV=((0.,0.),(1.,0.),(1.,1.),(0.,1.))
 a=[(UV[f.index(k)],v)for k,v in zip(ix,wt)]
 return tuple(sum(p[j]*v for p,v in a)for j in range(2))
class LocalSubdivision:
 def __init__(self,faces,nodes):
  self.faces=tuple(tuple(v)for v in faces);target={tuple(q['trunk_face_indices'])for q in nodes}
  self.lookup={f:i for i,f in enumerate(self.faces)if f in target};assert len(self.lookup)==len(target)
  self.incident=collections.defaultdict(list);self.edges=collections.defaultdict(list)
  # Need exactly the 1-ring of every face vertex for native CC stencils.
  # The part around any actual insertion may include a triangulated true
  # collar, so do not assume every neighbor is a quad/regular valence.
  for i,f in enumerate(self.faces):
   for j,v in enumerate(f):
    self.incident[v].append(i);self.edges[tuple(sorted((v,f[(j+1)%len(f)])))].append(i)
  assert all(len(x)==2 for x in self.edges.values())
  self.face_stencil={};self.edge_stencil={};self.vertex_stencil={};self.patches={}
  self.plan={}
  for n in nodes:
   fi=self.lookup[tuple(n['trunk_face_indices'])];fv=self.faces[fi]
   near=sorted({j for v in fv for j in self.incident[v]})
   # Only the target control face and real adjacent tissue patches form the
   # anatomical neighborhood; ray intersections cannot jump to far branches.
   for j in near:
    if j not in self.patches:self.patches[j]=self.patch(j)
   used={i for j in near for q in self.patches[j]for v in q for i in v}
   a,b=projected_parameter(n);corner=0 if a<=.5 and b<=.5 else 1 if a>.5 and b<=.5 else 2 if a>.5 and b>.5 else 3
   # Native subquad order is old corner, outgoing edge, face center, incoming
   # edge. Exact source parameter unchanged on this refined topology.
   uv=((2*a,2*b),(2*b,2*(1-a)),(2*(1-a),2*(1-b)),(2*(1-b),2*a))[corner]
   assert min(uv)>=-1e-9 and max(uv)<=1+1e-9
   self.plan[n['id']]=(fi,near,corner,uv,sorted(used))
  self.indices=sorted({i for v in self.plan.values()for i in v[-1]})
 def face(self,i):
  if i not in self.face_stencil:self.face_stencil[i]={v:1/len(self.faces[i])for v in self.faces[i]}
  return self.face_stencil[i]
 def edge(self,a,b):
  e=tuple(sorted((a,b)))
  if e not in self.edge_stencil:self.edge_stencil[e]=combine([({e[0]:1.},.25),({e[1]:1.},.25),*((self.face(j),.25)for j in self.edges[e])])
  return self.edge_stencil[e]
 def vertex(self,v):
  if v not in self.vertex_stencil:
   fans=self.incident[v];adj={u for i in fans for j,a in enumerate(self.faces[i])if a==v for u in (self.faces[i][j-1],self.faces[i][(j+1)%len(self.faces[i])])};n=len(fans)
   assert len(adj)==n and n>=3
   # Standard interior-vertex Catmull Clark rule: (F+2R+(n-3)P)/n.
   self.vertex_stencil[v]=combine([({v:1.},(n-2)/n),*(({u:1.},1/(n*n))for u in sorted(adj)),*((self.face(i),1/(n*n))for i in fans)])
  return self.vertex_stencil[v]
 def patch(self,i):
  f=self.faces[i];c=self.face(i)
  return [(self.vertex(v),self.edge(v,f[(j+1)%len(f)]),c,self.edge(f[j-1],v))for j,v in enumerate(f)]
 def evaluate_patch(self,j,shape):
  return [tuple(point(v,shape)for v in q)for q in self.patches[j]]
 def calculate(self,node,shape,axes,frame,audit_old=False):
  fi,near,corner,uv,used=self.plan[node['id']];rad=tuple(node['actual_radial_direction'])
  own=self.evaluate_patch(fi,shape)
  q=own[corner];u,v=uv
  seed=estimate(estimate(q[0],q[1],u),estimate(q[3],q[2],u),v)
  # True native barrel around the measured source location. A bilinear
  # surface seed is not necessarily on a triangulated non-planar quad;
  # resolve both possible face tessellations from the same physical line.
  branch_hits=[];ownhits=[]
  for diag in (0,1):
   h=ray_quad(seed,rad,q,diag)
   if not h:
    # At a corner/edge tiny roundoff can select the sibling face. Use only
    # the same real control-face subquads; never a fabricated new seat.
    h=[a for qq in own for a in ray_quad(seed,rad,qq,diag)if abs(a)<.004]
   assert h,('actual source subdivided face has no radial intersection',node['id'],frame)
   # Select closest local physical intersection, not the opposite side or
   # a different overlying branch hidden behind the chosen tissue.
   ownhits.append(min(h,key=abs))
  # Conservative inner of the two real possible face diagonal estimates.
  # The inset is intentionally modest and derives from *this* actual local
  # bark's metric radial shrink and age rather than moving the whole leaf.
  old,cage,_=cage_seat(node,shape,axes,frame)
  actual_bark=sub(seed,mul(rad,-min(ownhits)))
  # Inset .30 to .75 mm as real local tangential quad width increases. This
  # bounds the insertion below juvenile petiole/blade lengths rather than
  # using several mm of adult wood near the thin advancing apex.
  width=norm(sub(q[1],q[0]))+norm(sub(q[2],q[3]))
  inset=min(.00075,.00030+.018*width)
  seat=sub(actual_bark,mul(rad,inset))
  result=dict(seat=seat,source_surface=actual_bark,physical_tissue_inset=inset,absolute_native_triangulation_disagreement=abs(ownhits[0]-ownhits[1]),cage_to_smoothed_shift=dot(sub(actual_bark,cage),rad))
  if audit_old:
   # Independent all adjacent patch ray; model both tessellations of
   # original native one-level evaluated topology. This mirrors the stock
   # radial ray direction and bounded travel from the actual support pivot.
   patches=[qq for j in near for qq in (own if j==fi else self.evaluate_patch(j,shape))]
   def hits(p,d):
    a=[x for qq in patches for x in ray_quad(p,rad,qq,d)if -.038-1e-9<=x<=.04+1e-9]
    return max(a)if a else None
   result['old_radial_depth_both_diagonals']=[hits(old,d)for d in (0,1)]
   result['corrected_radial_depth_both_diagonals']=[hits(seat,d)for d in (0,1)]
  return result
