"""Exact multi-cell actual material chart triangulation. Distinct from
angular/monotone strip annulus; constrained edge flips on immutable chart
vertices. Verification requires exact original outer and inner boundary
edges, no duplicate points, positive chart triangle areas, and same
annulus area. No jitter, remesh, or geometric tolerance relaxation."""
import numpy as np,collections
from scipy.spatial import Delaunay

def orient(a,b,c):return float((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
def signed(P):return float(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1))*.5)
def inside(q,P):
 x,y=q;return bool(sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]for a,b in zip(P,np.roll(P,-1,axis=0)))%2)
def annulus(O,I,outer,inner):
 assert signed(O)>0 and signed(I)>0;X=np.concatenate((O,I));n=len(O);m=len(I);assert len(np.unique(X,axis=0))==n+m
 out=[(j,(j+1)%n)for j in range(n)];ins=[(n+j,n+(j+1)%m)for j in range(m)];constraints=[tuple(sorted(q))for q in out+ins]
 def cross(e,f):
  if set(e)&set(f):return False
  a,b=X[list(e)];c,d=X[list(f)];return orient(a,b,c)*orient(a,b,d)<-1e-22 and orient(c,d,a)*orient(c,d,b)<-1e-22
 assert not any(cross(a,b)for i,a in enumerate(constraints)for b in constraints[i+1:]),'actual chart boundary physically self-crosses'
 def ccw(t):
  a,b,c=t;v=orient(X[a],X[b],X[c]);assert abs(v)>2e-14,('actual chart near-degenerate triangle',v);return (a,b,c)if v>0 else(a,c,b)
 T=[ccw(tuple(map(int,t)))for t in Delaunay(X).simplices];fixed=set();flips=0
 def edges():
  E=collections.defaultdict(list)
  for j,t in enumerate(T):
   for a,b in zip(t,t[1:]+t[:1]):E[tuple(sorted((a,b)))].append(j)
  return E
 for target in constraints:
  seen=set()
  while True:
   E=edges()
   if target in E:fixed.add(target);break
   state=tuple(sorted(tuple(sorted(x))for x in T));assert state not in seen,'constrained material flip cycle';seen.add(state)
   candidates=[]
   for e,js in E.items():
    if e in fixed or len(js)!=2 or not cross(e,target):continue
    c=next(v for v in T[js[0]]if v not in e);d=next(v for v in T[js[1]]if v not in e);f=tuple(sorted((c,d)))
    if f in E or not cross(e,f)or any(cross(f,z)for z in fixed):continue
    candidates.append((cross(f,target),e,js,c,d))
   assert candidates,'no valid exact constraint edge flip exists for actual chart'
   _,(a,b),js,c,d=min(candidates,key=lambda x:(x[0],x[1]));T[js[0]]=ccw((c,d,a));T[js[1]]=ccw((d,c,b));flips+=1
 chart=[t for t in T if inside(X[list(t)].mean(0),O)and not inside(X[list(t)].mean(0),I)];area=[.5*orient(*X[list(t)])for t in chart];assert chart and min(area)>1e-14 and abs(sum(area)-(signed(O)-signed(I)))<1e-10
 ec=collections.Counter(tuple(sorted((a,b)))for t in chart for a,b in zip(t,t[1:]+t[:1]));assert set(e for e,c in ec.items()if c==1)==set(constraints)and all(c in(1,2)for c in ec.values())
 # Ensure no internal edges cross immutable material boundaries.
 assert not any(cross(e,f)for e in ec for f in constraints);ids=outer+inner;faces=[tuple(ids[j]for j in t)for t in chart]
 return faces,dict(actual_constrained_chart_flips=flips,actual_min_chart_area=min(area),actual_annulus_area=sum(area),actual_footprint_area=signed(I),actual_exact_boundary_edges=len(constraints))
