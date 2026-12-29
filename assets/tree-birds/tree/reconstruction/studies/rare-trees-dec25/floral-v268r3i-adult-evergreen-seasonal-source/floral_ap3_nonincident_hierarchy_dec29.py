"""Exact nonincident-contact audit: shared source vertex vs entire target
face is already excluded by original post-SAT predicate. Exclude those
pairs before SAT, preserving exact original nonincident candidates and
all scalar predicates. No collision tolerances or caps changed."""
import numpy as np
from floral_ap3_conservative_spatial_hierarchy_v2_dec29 import Hierarchy
def make_nonincident(conservative_survivors,tri_contact):
 def contact(X,Y,F):
  ii,x,iiF,xlo,xhi=X;jj,y,jjF,ylo,yhi=Y
  tree=Hierarchy(ylo,yhi);L=max(map(len,F));face=np.full((len(F),L),-1,int)
  for i,f in enumerate(F):face[i,:len(f)]=f
  hits=[];tests=0;incident=0
  for xx,yy in tree.leaf_pairs(xlo,xhi):
   tests+=len(xx);same=np.any(ii[xx,:,None]==face[jjF[yy],None,:],axis=(1,2));incident+=int(same.sum());xx=xx[~same];yy=yy[~same]
   for s in range(0,len(xx),256):
    a=xx[s:s+256];b=yy[s:s+256];survive=conservative_survivors(x[a],y[b])
    for k,z in zip(a[survive],b[survive]):
     if tri_contact(x[k],y[z]):hits.append((int(k),int(jjF[z]),tuple(map(int,ii[k]))))
  return hits,tests,incident
 return contact
