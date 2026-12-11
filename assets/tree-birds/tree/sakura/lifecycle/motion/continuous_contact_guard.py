"""Conservative piecewise-linear triangle trajectory guard; finite unresolved intervals fail closed."""
from dataclasses import dataclass
from math import isfinite, sqrt
from itertools import product

def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def mul(a,t): return tuple(x*t for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def mag(a):return sqrt(dot(a,a))
def mix(a,b,t):return add(a,mul(sub(b,a),t))
@dataclass(frozen=True)
class Track:
 a:tuple; b:tuple
 def __post_init__(self):
  if len(self.a)!=3 or len(self.b)!=3 or any(len(p)!=3 or not all(isfinite(x) for x in p) for p in self.a+self.b):
   raise ValueError('Need finite matched triangular corner trajectories')
 def at(self,t):
  if not (0.<=t<=1.):raise ValueError('Outside defined interval')
  return tuple(mix(p,q,t) for p,q in zip(self.a,self.b))
 def bounds(self,i,j):
  ps=self.at(i)+self.at(j)
  return tuple(min(p[k] for p in ps) for k in range(3))+tuple(max(p[k] for p in ps) for k in range(3))
 def axes(self,t):
  p=self.at(t);e=tuple(sub(p[(i+1)%3],p[i]) for i in range(3));return e,cross(e[0],e[1])

def axes(A,B,t):
 ea,na=A.axes(t);eb,nb=B.axes(t)
 return [(1.,0.,0.),(0.,1.,0.),(0.,0.,1.),na,nb]+[cross(a,b) for a,b in product(ea,eb)]+[cross(na,a) for a in ea]+[cross(nb,b) for b in eb]

def clear_by_axes(A,B,l,h,padding):
 # Midpoint constructs candidate axes, but the interval certificate uses the
 # projected extrema of all moving vertices at both ends, not sampled overlap.
 for v in axes(A,B,(l+h)/2):
  m=mag(v)
  if m<1e-14:continue
  sa=[dot(p,v) for p in A.at(l)+A.at(h)]
  sb=[dot(p,v) for p in B.at(l)+B.at(h)]
  if max(sa)+m*padding<min(sb) or max(sb)+m*padding<min(sa):return True
 return False

def certify(A,B,intersects=None,epsilon=2e-6,max_depth=16,max_nodes=4096):
 """Return a sorted interval receipt; None is never interpreted as no contact."""
 if epsilon<0 or max_depth<0 or max_nodes<1:raise ValueError('Invalid geometry guard')
 certified=0;hit=[];unresolved=[];visits=0
 def recurse(l,h,level):
  nonlocal certified,visits
  if visits>=max_nodes:
   unresolved.append([l,h]);return
  visits+=1
  if clear_by_axes(A,B,l,h,epsilon):
   certified+=1;return
  m=(l+h)/2
  if intersects is not None and intersects(A.at(m),B.at(m)):
   hit.append([l,m,h]);return
  if level>=max_depth:
   unresolved.append([l,h]);return
  recurse(l,m,level+1);recurse(m,h,level+1)
 recurse(0.,1.,0)
 return dict(clear=not(hit or unresolved),certified_disjoint_intervals=certified,explicit_hit=hit,unresolved=unresolved,visited=visits)

def test():
 # The two triangles are identical in projection and coincide at t=.25.
 # Start, midpoint and end all have nonzero plane separation.
 base=((0.,0.,0.),(1.,0.,0.),(0.,1.,0.))
 still=Track(base,base)
 passing=Track(tuple((x,y,-.25) for x,y,_ in base),tuple((x,y,.75) for x,y,_ in base))
 cross_at=lambda a,b: abs(a[0][2]-b[0][2])<1.e-12 and a[0][:2]==b[0][:2]
 assert not any(cross_at(still.at(t),passing.at(t)) for t in (0.,.5,1.))
 r=certify(still,passing,cross_at,max_depth=10)
 assert not r['clear'] and any(h[1]==.25 for h in r['explicit_hit'])
 unknown=certify(still,passing,max_depth=10)
 assert not unknown['clear'] and unknown['unresolved']
 outside=Track(tuple((x+2,y,0) for x,y,_ in base),tuple((x+2,y,1) for x,y,_ in base))
 assert certify(still,outside)['clear']
 exhausted=certify(still,still,max_nodes=3)
 assert not exhausted['clear'] and exhausted['visited']==3
 return dict(tunneling=r,intersection_without_narrow_test=unknown['unresolved'],clear_nonintersecting=True,
             assumptions="Exact vertex correspondence, fixed triangle topology, explicitly defined piecewise linear world trajectories only. Only positive separating certificates prove clear; undefined trajectories not evaluated.")
if __name__=='__main__':
 import json
 print(json.dumps(test(),indent=2))
