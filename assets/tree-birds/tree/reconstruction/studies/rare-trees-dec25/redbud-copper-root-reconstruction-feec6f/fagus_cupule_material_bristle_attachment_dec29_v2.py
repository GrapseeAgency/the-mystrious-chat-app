"""Only original held bristles: nearest actually compatible material
edge and local normal emergence; preserve qualified first 112 exactly.
No altered valve/nut geometry, original length/radius or opening key.
"""
import numpy as np
from fagus_cupule_material_bristle_attachment_dec29_v1 import original_valve,original_bristle,material_frame,attachment as v1
from audit_fagus_cupule_material_bristle_attachment_dec29_v2 import cubic_dot,min_poly
def build(q,idx,j,k,t):
 A,B=original_valve(q);p0,p1,pa0,pa1=original_bristle(q,idx);ac,_,_,N=material_frame(A,j,k,t);ao,_,_,ON=material_frame(B,j,k,t)
 L=float(np.linalg.norm(p1-p0));inset=.00074*.25
 # Stiff existing cupule bristle extends along local material normal rather
 # than attempting a tangent-directed free spur through an opening valve.
 C=np.array((ac-inset*N,ac+(L-inset)*N));O=np.array((ao-inset*ON,ao+(L-inset)*ON))
 rec={'row':j,'edge':k,'fraction':t,'anchorClosed':ac,'anchorOpen':ao,'originalLengthM':L,'baseInsetAlongAxisM':inset,'originalClosedBaseToNewAnchorM':float(np.linalg.norm(p0-ac)),'originalOpenBaseToNewAnchorM':float(np.linalg.norm(pa0-ao))}
 return C,O,rec
def checks(q,C,O,r):
 A,B=original_valve(q);j,k,t=r['row'],r['edge'],r['fraction'];a0=A[j,k]*(1-t)+A[j,k+1]*t;a1=B[j,k]*(1-t)+B[j,k+1]*t;d0=C[1]-C[0];d1=O[1]-O[0];rad0=np.r_[a0[:2],0.];rad1=np.r_[a1[:2],0.]
 edge={(j,k),(j,k+1)};out=[]
 for i in (j-1,j):
  Q=[(i,k),(i,k+1),(i+1,k+1),(i+1,k)]
  for fan in (0,1):
   V=Q[fan:]+Q[:fan]
   for T in ((V[0],V[1],V[2]),(V[0],V[2],V[3])):
    if not edge.issubset(T):continue
    X=np.array([A[v] for v in T]);Y=np.array([B[v] for v in T]);rad=cubic_dot(X,Y,rad0,rad1);sign=1 if rad[0]>0 else -1
    out.append((min_poly(rad*sign),min_poly(cubic_dot(X,Y,d0,d1)*sign)))
 return out
def find(q,idx):
 A,_=original_valve(q);p0,*_=original_bristle(q,idx);choices=[]
 for j in range(1,8):
  for k in range(7):
   d=A[j,k+1]-A[j,k];t=float(np.clip((p0-A[j,k])@d/(d@d),0,1));a=A[j,k]+t*d
   choices.append((float(np.linalg.norm(p0-a)),j,k,t))
 for _,j,k,t in sorted(choices):
  C,O,r=build(q,idx,j,k,t);v=checks(q,C,O,r)
  if len(v)==4 and all(a>0 and b>0 for a,b in v):return C,O,r
 raise RuntimeError('no original material edge with exact full opening outward cone')
def attachment(q,idx,held,stations):
 if idx not in held:return v1(q,idx)
 j,k,t=stations[idx];return build(q,idx,j,k,t)
def add_bristle(p,q,idx,lin,held,stations):
 C,O,_=attachment(q,idx,held,stations);p.tube(C,[.00074,.000065],[lin('916d42'),lin('af8657')],0,3,alt_points=O)
