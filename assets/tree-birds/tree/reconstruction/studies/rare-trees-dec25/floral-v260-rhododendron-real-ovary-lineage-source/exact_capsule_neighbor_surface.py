"""Actual new source fruit truss neighbor valve triangle contact screen.
Use conservative broadphase AABB and exact segment-to-triangle minimum
distance for actual triangulated valve surfaces. Not convex hull
assumption or visual claim. Geometry-only source validation.
"""
import math
from species_capsule_dehiscence import valve_points
from physical_seed_corridor import segtri
def triangles_by_pod(mesh,vertices_by_pod,fraction):
 v=valve_points(mesh,fraction);pod={i:k for k,inds in vertices_by_pod.items()for i in inds};out={k:[]for k in vertices_by_pod}
 for f in mesh.faces:
  k=pod[f[0]];assert all(pod[i]==k for i in f)
  for j in range(1,len(f)-1):
   a,b,c=(v[i]for i in(f[0],f[j],f[j+1]));lo=tuple(min(x[i]for x in(a,b,c))for i in range(3));hi=tuple(max(x[i]for x in(a,b,c))for i in range(3));out[k].append((a,b,c,lo,hi))
 return out
def pair_contacts(a,b,limit=1e-8):
 hits=0;checks=0;near=1e9;eps=limit*limit
 for p,q,r,lo,hi in a:
  for x,y,z,l2,h2 in b:
   if any(hi[i]+limit<l2[i]or h2[i]+limit<lo[i]for i in range(3)):continue
   checks+=1
   d=min(segtri(p,q,x,y,z),segtri(q,r,x,y,z),segtri(r,p,x,y,z),segtri(x,y,p,q,r),segtri(y,z,p,q,r),segtri(z,x,p,q,r));near=min(near,math.sqrt(d))
   if d<eps:hits+=1
 return hits,checks,(near if near<1e8 else None)
