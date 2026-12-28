"""Exact convex swept volume of original rigid seed translated along
a line segment. Capsule/peer surface triangles are checked against full
continuous swept hull; original finite source threshold unchanged.
No timing/flight or new seed geometry introduced.
"""
import numpy as np
from scipy.spatial import ConvexHull
def swept(start,delta):
 start=np.asarray(start);end=start+np.asarray(delta);P=np.concatenate((start,end));h=ConvexHull(P)
 return P,h.simplices,h.equations
def contained_vertices(equations,triangles,margin):
 # Convex hull plane normals are unit; a surface vertex within every
 # halfspace including margin is conservatively classified contact.
 if not len(triangles):return False
 P=np.asarray(triangles).reshape(-1,3)
 return bool(np.any(np.max(P@equations[:,:3].T+equations[:,3],axis=1)<=margin))
def candidate_directions(axis,rad):
 axis=np.asarray(axis);axis/=np.linalg.norm(axis);rad=np.asarray(rad);rad-=axis*(rad@axis)
 assert np.linalg.norm(rad)>1e-12;rad/=np.linalg.norm(rad);side=np.cross(axis,rad)
 for z in (0.,.35,.7,1.15,1.8,3.0):
  for phi in ((0.,)if z==0 else(0.,.52,-.52,1.05,-1.05)):
   d=axis+z*(np.cos(phi)*rad+np.sin(phi)*side);yield d/np.linalg.norm(d)
