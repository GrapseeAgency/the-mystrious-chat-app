"""Efficient exact equivalent of existing local root/collar triangle crossing gate.

Same native face fan triangulation, same original shared-index exclusions,
same inclusive AABB candidate definition, same strict edge-interior tests and
grade margin. Sorted x-interval sweep replaces exhaustive all-pairs boxes.
No changes to actual root geometry, native shader, runtime or guard.
"""
from __future__ import annotations
import numpy as np
from grounded_root_relief import grade,need
def local_face_triangles(nv,offsets,flat,root_ids,basal):
 mark=np.zeros(nv,dtype=bool);mark[np.r_[root_ids,basal]]=True
 fs=np.flatnonzero(np.add.reduceat(mark[flat].astype(np.int8),offsets[:-1])>0)
 tris=[];face=[]
 for f in fs:
  q=flat[offsets[f]:offsets[f+1]]
  tris.extend((q[0],q[k],q[k+1]) for k in range(1,len(q)-1));face.extend([f]*(len(q)-2))
 return np.asarray(tris,dtype=np.int32),np.asarray(face,dtype=np.int32)
def screen(xyz,triangles,face_ids):
 t=triangles;f=face_ids;p=xyz[t].astype(np.float64);mn=p.min(axis=1);mx=p.max(axis=1)
 order=np.argsort(mn[:,0],kind="stable");mna=mn[order];mxa=mx[order]
 end=np.searchsorted(mna[:,0],mxa[:,0],side="right");pairs=[]
 for i in range(len(t)):
  j=np.arange(i+1,end[i],dtype=np.int32)
  if not len(j):continue
  # Since the sorted min-X interval start at j is >= min-X_i, and <= max-X_i,
  # the original inclusive X test holds automatically. Exact Y/Z test remains.
  valid=np.all((mxa[i,1:]>=mna[j,1:])&(mna[i,1:]<=mxa[j,1:]),axis=1);j=j[valid]
  if not len(j):continue
  a=order[i];b=order[j];valid=~np.any(t[a,:,None]==t[b,None,:],axis=(1,2));b=b[valid]
  if len(b):pairs.append(np.column_stack((np.full(len(b),a,dtype=np.int32),b)))
 ij=np.concatenate(pairs,axis=0) if pairs else np.empty((0,2),dtype=np.int32)
 # Orient pairs identically to the original exact gate, including candidate
 # counts; both directed intersection checks are unchanged.
 if len(ij):
  ij.sort(axis=1);ij=ij[np.lexsort((ij[:,1],ij[:,0]))]
 a=p[ij[:,0]];b=p[ij[:,1]];hit=np.zeros(len(ij),dtype=bool);above=np.zeros(len(ij),dtype=bool)
 for x,y in ((a,b),(b,a)):
  for k in range(3):
   o=x[:,k];d=x[:,(k+1)%3]-o;e1=y[:,1]-y[:,0];e2=y[:,2]-y[:,0]
   h=np.cross(d,e2);det=np.einsum("ij,ij->i",e1,h);sel=np.abs(det)>1e-12
   inv=np.zeros(len(det));inv[sel]=1/det[sel];ss=o-y[:,0];u=inv*np.einsum("ij,ij->i",ss,h);q=np.cross(ss,e1);v=inv*np.einsum("ij,ij->i",d,q);tt=inv*np.einsum("ij,ij->i",e2,q)
   yes=sel&(u>1e-5)&(v>1e-5)&(u+v<1.-1e-5)&(tt>1e-5)&(tt<1.-1e-5)
   hit|=yes;pt=o+d*tt[:,None];above|=yes&(pt[:,2]>grade(pt[:,0],pt[:,1])+.001)
 return {"local_triangles":len(t),"candidates":len(ij),"strict_nonadjacent_cross_pairs":int(hit.sum()),"strict_above_grade_cross_pairs":int(above.sum()),"above_grade_face_ids":sorted(set(f[ij[above]].reshape(-1).tolist()))}
