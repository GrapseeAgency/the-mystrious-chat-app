"""Actual original Cam three seed local exit from existing release date.
Conservative continuous rigid-valve sweep using endpoint convex hull plus
analytic rotation chord interpolation error r*theta^2/8. No timeline
fabrication or new seed; exact seed convex linear swept volumes and
relative moving peer test. Local only, flight/ground after exit held.
"""
import numpy as np
from scipy.spatial import ConvexHull
from floral_ap3_rhodo_seed_swept_exit_dec28 import swept,contained_vertices,candidate_directions
from floral_ap3_camellia_actual_capsule_rigid_opening_dec28 import prepare,rigid
def envelope(g,u,parts,tris,diag):
 P,T,R=prepare(g);A=rigid(g,u,(P,T,R));B=rigid(g,1.,(P,T,R));out=[]
 offsets=np.array([(i,j,k)for i in(-1.,1.)for j in(-1.,1.)for k in(-1.,1.)])
 for j,a in enumerate(parts):
  if a['name'].startswith('seed'):continue
  for fid in a['faces']:
   for tr in tris(g.f[fid],diag):
    x=A[list(tr)];y=B[list(tr)]
    if j<3:
     (ids,h,axis,theta),delay=R[j];k=float(np.clip((u-delay)/(1-delay),0,1));angle=theta*(1-k);rad=float(np.linalg.norm(P[list(tr)]-h,axis=1).max())
     # For vector-valued rotation curve over normalized t, norm of second
     # derivative <= r*angle²; linear interpolation deviation <= /8.
     sag=rad*angle*angle/8
    else:sag=0.
    lo=np.minimum(x.min(0),y.min(0))-sag;hi=np.maximum(x.max(0),y.max(0))+sag
    out.append((j,fid,x,y,sag,lo,hi))
 return A,B,out,offsets
