"""Stock Blender 4.3.2 source-native one-level LIMIT surface seat.

The actual stored modifier has no UseRecursiveSubdivision flag. It evaluates
smooth limit positions at one-level tessellation vertices, not merely one
recursive cage step. Use the standard smooth limit stencil in the all-quad
first refinement. For a valence n: (n²*vertex + 4*sum(all n edge-neighbors)
+ sum(all n opposite-face corners)) / (n*(n+5)). Refined extraordinary
vertices keep their actual valence. Original trunk and leaf source remain
unchanged. This source does not execute bpy or Blender.
"""
from subdivided_apical_seats import LocalSubdivision,combine
# Blender Foundation stock DNA flag and Pixar OpenSubdiv smooth limit mask:
# https://raw.githubusercontent.com/blender/blender/v4.3.2/source/blender/makesdna/DNA_modifier_types.h
# https://raw.githubusercontent.com/PixarAnimationStudios/OpenSubdiv/v3_6_0/opensubdiv/sdc/catmarkScheme.h
def limit(center,neighbors,opposites):
 n=len(neighbors);assert n>=3 and len(opposites)==n
 w=1/(n*(n+5))
 return combine([(center,n*n*w),*((p,4*w)for p in neighbors),*((p,w)for p in opposites)])
class LimitSubdivision(LocalSubdivision):
 def __init__(self,faces,nodes):
  self.lv={};self.le={};self.lf={}
  super().__init__(faces,nodes)
 def limit_vertex(self,v):
  if v not in self.lv:
   fans=self.incident[v];adj=sorted({u for i in fans for j,a in enumerate(self.faces[i])if a==v for u in (self.faces[i][j-1],self.faces[i][(j+1)%len(self.faces[i])])})
   self.lv[v]=limit(self.vertex(v),[self.edge(v,u)for u in adj],[self.face(j)for j in fans])
  return self.lv[v]
 def limit_edge(self,a,b):
  e=tuple(sorted((a,b)))
  if e not in self.le:
   neighbors=[self.vertex(a),self.vertex(b),*(self.face(i)for i in self.edges[e])];opposites=[]
   for i in self.edges[e]:
    f=self.faces[i]
    for v,other in ((a,b),(b,a)):
     j=f.index(v);u=f[j-1]if f[(j+1)%len(f)]==other else f[(j+1)%len(f)]
     assert u!=other;opposites.append(self.edge(v,u))
   self.le[e]=limit(self.edge(a,b),neighbors,opposites)
  return self.le[e]
 def limit_face(self,i):
  if i not in self.lf:
   f=self.faces[i];self.lf[i]=limit(self.face(i),[self.edge(v,f[(j+1)%len(f)])for j,v in enumerate(f)],[self.vertex(v)for v in f])
  return self.lf[i]
 def patch(self,i):
  f=self.faces[i];c=self.limit_face(i)
  return [(self.limit_vertex(v),self.limit_edge(v,f[(j+1)%len(f)]),c,self.limit_edge(f[j-1],v))for j,v in enumerate(f)]
