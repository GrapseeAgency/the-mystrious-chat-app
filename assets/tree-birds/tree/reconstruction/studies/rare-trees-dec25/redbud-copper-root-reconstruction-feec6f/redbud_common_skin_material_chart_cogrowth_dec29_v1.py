"""Dynamic material path rather than world-space linear skin interpolation.
Actual parent raw source geometry and normalized original ring chart
coordinate evaluated together. Original two-age common topology, fixed
base station barycentric weights; interpolate actual material *ring
index* and angular coordinate so physical source axial arclength changes
naturally. No native or original all-date source claim.
"""
import numpy as np
from redbud_f166_f282_common_material_skin_topology_dec29_v1 import TOTAL
def chart(s,p):
 U,J=p;i=int(np.clip(np.searchsorted(s['arc'],U,side='right')-1,0,len(s['arc'])-2));t=float((U-s['arc'][i])/(s['arc'][i+1]-s['arc'][i]))
 return np.array((i+t,J),float)
def source_map(stages,rec):
 A,B=stages;ref={row['newID']:row['baseMaterialStationWeights'] for row in rec['commonMaterialStationRows']};ids=sorted(set(A['coords'])|set(ref));out=[]
 for i in ids:
  if i in ref:
   # Preserve exact common station coordinates through material age.
   P=[sum(s['coords'][v]*w for v,w in ref[i]) for s in stages]
  else:P=[s['coords'][i] for s in stages]
  out.append([chart(s,p) for s,p in zip(stages,P)])
 return np.asarray(ids,int),np.asarray(out,float)
def evaluate(stages,rec,weight):
 ids,coords=source_map(stages,rec);A,B=stages;n=A['n'];b=A['base'];need=A['base']==B['base'] and n==B['n']
 if not need:raise RuntimeError('original parent material station identity changed')
 G=[s['raw'][s['ix'][np.arange(b,b+8*n)]].reshape(8,n,3).astype(float) for s in stages];G=(1-weight)*G[0]+weight*G[1]
 uv=(1-weight)*coords[:,0]+weight*coords[:,1];vals=[]
 for R,J in uv:
  i=int(np.clip(np.floor(R),0,len(G)-2));t=float(R-i);k=int(np.floor(J));v=float(J-k);A0=G[i,k%n];B0=G[i,(k+1)%n];D0=G[i+1,k%n];E0=G[i+1,(k+1)%n]
  X=A0*(1-v)+B0*(v-t)+E0*t if v>=t else A0*(1-t)+E0*v+D0*(t-v)
  vals.append(X)
 return ids,np.asarray(vals,float)
