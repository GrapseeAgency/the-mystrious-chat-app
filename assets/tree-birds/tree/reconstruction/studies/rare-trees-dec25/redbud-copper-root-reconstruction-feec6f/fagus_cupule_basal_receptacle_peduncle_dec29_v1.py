"""Actual original Fagus mature cupule donor floats ~8mm above its source
host: old four valve surfaces and both nuts start at z≈8mm, no stalk or
common receptacle. Attach a common basal cup and tapered peduncle to the
exact 32 existing valve basal vertices, keeping every old vertex, nut,
bristle, valve motion key and actor clock. New source indexed after all old
geometry, exact shared rim. Artist receptacle shape from actual body gap
and inherited female flower peduncle root radius, not new fruit dimensions.
"""
import numpy as np
from fagus_cupule_material_bristle_attachment_dec29_v1 import original_valve
OLD_COUNT=1152
RIM_IDS=tuple(q*282+i for q in range(4) for i in range(8))
def make(A,B):
 A=np.asarray(A,float);B=np.asarray(B,float)
 if A.shape!=B.shape or len(A)<OLD_COUNT:raise RuntimeError('exact original donor vertices needed')
 oldA=np.concatenate([original_valve(q)[0][0] for q in range(4)]);oldB=np.concatenate([original_valve(q)[1][0] for q in range(4)])
 rim=np.asarray(RIM_IDS,int)
 if not np.allclose(A[rim],oldA,atol=2e-9,rtol=0) or not np.allclose(B[rim],oldB,atol=2e-9,rtol=0):raise RuntimeError('actual original valve basal material rows do not match')
 if np.any(np.diff(np.unwrap(np.arctan2(A[rim,1],A[rim,0])))<=0):raise RuntimeError('original cyclic rim order changed')
 root=.00077 # original paired female two-pedicel donor source root radius
 # Four actual below-rim rings, smooth cubic flare beginning near halfway
 # along the existing measured empty distance. Closed/open share rim IDs.
 pts=[];alt=[];n=len(rim);F=[]
 for t in (0.,.32,.61,.82):
  w=max(0.,(t-.32)/.68);s=w*w*(3-2*w)
  for X,D in ((A,pts),(B,alt)):
   r=X[rim];rad=np.linalg.norm(r[:,:2],axis=1);xy=r[:,:2]/rad[:,None]
   R=root+(rad-root)*s;L=r[:,2]*t;D.extend(np.column_stack((xy*R[:,None],L)))
 start=len(A);rings=[list(range(start+i*n,start+(i+1)*n)) for i in range(4)]+[rim.tolist()]
 for u,v in zip(rings[:-1],rings[1:]):
  F.extend((u[j],u[(j+1)%n],v[(j+1)%n],v[j]) for j in range(n))
 F.append(tuple(reversed(rings[0])))
 return np.asarray(pts),np.asarray(alt),F
def add(p,lin):
 A,B,F=make(p.v,p.alt);n=len(A)
 for i,(a,b) in enumerate(zip(A,B)):
  # Old female/fruit artist browns, darker basally, greener collar.
  c=lin(('826a47','826a47','916d42','95744c')[min(3,i//32)])
  p.pt(a,c,b)
 for f in F:p.face(f,0)
 return n,len(F)
