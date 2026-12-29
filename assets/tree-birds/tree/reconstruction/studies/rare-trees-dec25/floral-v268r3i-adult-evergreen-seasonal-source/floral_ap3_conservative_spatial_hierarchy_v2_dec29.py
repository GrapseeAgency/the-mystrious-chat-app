"""Conservative exact AABB hierarchy, same 1e-10 broad padding and exact
scalar SAT on every uncertain/narrow candidate. Partition disjoint index
sets; no approximate geometry or pair limit. Cache immutable Y trees."""
import numpy as np
class Hierarchy:
 def __init__(self,lo,hi,leaf=64):
  self.lo=lo;self.hi=hi;self.nodes=[];self.root=self.build(np.arange(len(lo)),leaf)
 def build(self,ids,leaf):
  low=self.lo[ids].min(0);high=self.hi[ids].max(0);i=len(self.nodes);self.nodes.append(None)
  if len(ids)<=leaf:self.nodes[i]=(low,high,ids,None,None)
  else:
   c=(self.lo[ids]+self.hi[ids])*.5;axis=int(np.argmax(np.ptp(c,axis=0)));order=np.argsort(c[:,axis],kind='stable');k=len(ids)//2;a=self.build(ids[order[:k]],leaf);b=self.build(ids[order[k:]],leaf);self.nodes[i]=(low,high,None,a,b)
  return i
 def leaf_pairs(self,xlo,xhi,pad=1e-10):
  # Every actual broad pair remains in exactly one disjoint leaf. Both
  # ancestors' enclosures and final exact triangle boxes use original pad.
  stack=[(self.root,np.arange(len(xlo)))]
  while stack:
   i,ids=stack.pop();lo,hi,m,a,b=self.nodes[i];q=ids[np.all(xhi[ids]>=lo-pad,axis=1)&np.all(xlo[ids]<=hi+pad,axis=1)]
   if not len(q):continue
   if m is not None:
    for s in range(0,len(q),96):
     u=q[s:s+96];mask=np.all(self.hi[m][None,:,:]>=xlo[u,None,:]-pad,axis=2)&np.all(self.lo[m][None,:,:]<=xhi[u,None,:]+pad,axis=2);v,w=np.nonzero(mask)
     if len(v):yield u[v],m[w]
   else:stack.extend(((a,q),(b,q)))
def make_contact(conservative_survivors,tri_contact):
 cache={}
 def get_tree(Y):
  # Hold arrays in cache, so object IDs cannot be re-used within audit.
  k=id(Y[1]);q=cache.get(k)
  if q is None:q=(Y,Hierarchy(Y[3],Y[4]));cache[k]=q
  assert q[0][1] is Y[1];return q[1]
 def contact(X,Y,limit=False):
  ii,x,iiF,xlo,xhi=X;jj,y,jjF,ylo,yhi=Y
  if np.any(xhi.max(0)<ylo.min(0)-1e-10) or np.any(yhi.max(0)<xlo.min(0)-1e-10):return [],0
  tree=get_tree(Y);hits=[];tests=0
  for xx,yy in tree.leaf_pairs(xlo,xhi):
   tests+=len(xx)
   for s in range(0,len(xx),256):
    a=xx[s:s+256];b=yy[s:s+256];survive=conservative_survivors(x[a],y[b])
    for k,z in zip(a[survive],b[survive]):
     if tri_contact(x[k],y[z]):hits.append((int(k),int(jjF[z]),tuple(map(int,ii[k]))))
  return hits,tests
 return contact
