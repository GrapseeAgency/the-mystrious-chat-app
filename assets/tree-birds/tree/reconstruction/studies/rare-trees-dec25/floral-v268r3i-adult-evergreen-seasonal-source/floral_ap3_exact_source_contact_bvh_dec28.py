"""Ordinary source-only deterministic AABB hierarchy + unchanged SAT gap.
No geometric tolerance or sampling change. Tree only eliminates pairs with
a coordinate separating margin > the exact previously prescribed 3um.
"""
import numpy as np
MARGIN=3e-6
class Node:
 def __init__(self,lo,hi,ix):
  self.lo=lo[ix].min(0);self.hi=hi[ix].max(0);self.ix=ix
  self.left=self.right=None
  if len(ix)>24:
   span=np.ptp((lo[ix]+hi[ix])*.5,axis=0);k=int(np.argmax(span))
   order=ix[np.argsort((lo[ix,k]+hi[ix,k])*.5,kind='stable')];n=len(order)//2
   self.left=Node(lo,hi,order[:n]);self.right=Node(lo,hi,order[n:]);self.ix=None
def reject(a,b,margin):
 return bool(np.any(a.lo>b.hi+margin)or np.any(b.lo>a.hi+margin))
def overlapping(A,B,margin):
 al,ah=A[3],A[4];bl,bh=B[3],B[4]
 # Actual axis-aligned global cull (same coordinate rule as old).
 ai=np.flatnonzero(np.all(ah>=bl.min(0)-margin,axis=1)&np.all(al<=bh.max(0)+margin,axis=1))
 bi=np.flatnonzero(np.all(bh>=al.min(0)-margin,axis=1)&np.all(bl<=ah.max(0)+margin,axis=1))
 if not len(ai)or not len(bi):return
 root=(Node(al,ah,ai),Node(bl,bh,bi));queue=[root]
 while queue:
  a,b=queue.pop()
  if reject(a,b,margin):continue
  if a.ix is not None and b.ix is not None:
   x=a.ix;y=b.ix
   yes=np.all(ah[x,None,:]>=bl[y][None,:,:]-margin,axis=-1)&np.all(al[x,None,:]<=bh[y][None,:,:]+margin,axis=-1)
   i,j=np.nonzero(yes)
   if len(i):yield x[i],y[j]
  elif b.ix is not None or (a.ix is None and np.prod(a.hi-a.lo)>=np.prod(b.hi-b.lo)):
   queue.extend(((a.left,b),(a.right,b)))
  else:queue.extend(((a,b.left),(a,b.right)))
def vector_gap(x,y):
 # Exactly the original bounded_gap axis roster, normalization and
 # two-sided projection max separation, independently batched.
 u=np.roll(x,-1,axis=1)-x;v=np.roll(y,-1,axis=1)-y
 m=np.cross(u[:,0],u[:,1]);n=np.cross(v[:,0],v[:,1])
 w=np.concatenate((m[:,None,:],n[:,None,:],np.cross(u[:,:,None,:],v[:,None,:,:]).reshape(-1,9,3),np.cross(m[:,None,:],u),np.cross(n[:,None,:],v)),axis=1)
 ln=np.linalg.norm(w,axis=-1);valid=ln>1e-19
 w=w/np.where(valid,ln,1.)[:,:,None]
 xx=np.einsum('bik,bjk->bij',x,w);yy=np.einsum('bik,bjk->bij',y,w)
 sep=np.maximum(xx.min(1)-yy.max(1),yy.min(1)-xx.max(1))
 return np.where(valid,sep,-np.inf).max(1)
def hits(A,B,bounded_gap,margin=MARGIN):
 assert margin==MARGIN
 x,xf=A[1],A[2];y,yf=B[1],B[2]
 pairs=set();count=0;boundary=0;bufx=[];bufy=[];size=0
 def flush():
  nonlocal count,boundary,size,bufx,bufy
  if not size:return
  ii=np.concatenate(bufx);jj=np.concatenate(bufy);g=vector_gap(x[ii],y[jj]);near=np.flatnonzero(np.abs(g-margin)<=1e-12)
  # same scalar original exact predicate for all borderline values;
  # no threshold drift permitted. Numerical guard is not a clearance.
  for k in near:g[k]=bounded_gap(x[ii[k]],y[jj[k]])
  boundary+=len(near);count+=len(g)
  for k in np.flatnonzero(g<=margin):pairs.add((int(xf[ii[k]]),int(yf[jj[k]])))
  bufx=[];bufy=[];size=0
 for i,j in overlapping(A,B,margin):
  bufx.append(i);bufy.append(j);size+=len(i)
  if size>=2048:flush()
 flush()
 return pairs,count,boundary
