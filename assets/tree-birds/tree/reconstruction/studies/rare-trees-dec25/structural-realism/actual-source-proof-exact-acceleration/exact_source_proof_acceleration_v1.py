"""Semantics-identical candidates for native root/upper pure source gates.
No fewer dates, source actors, tests or tolerances. All SAT, signed-shell
and contact decisions remain the original exact functions. Only reduce
provably redundant Cartesian AABB and repeated unchanged-point work.
Independent actual archive differential and full original receipt replay
required before root may use this optimization in a guarded lane.
"""
import numpy as np
def install(K):
 """Preserve original K['new_pairs'] inputs/outputs and exact pair
 order; only construct rows that can survive its original changed mask.
 The original SAT is called on exactly the same candidate arrays.
 """
 sat=K['sat'];changed_broad=K['changed_broad'];TOL=K['TOL'];EPS=K['EPS']
 def new_pairs(A,B,same=False,exclude_proximal_below=None):
  if not changed_broad(A,B):return np.empty((0,2),dtype='i4'),0
  eligible=B.valid.copy()
  if exclude_proximal_below is not None:
   k=exclude_proximal_below
   eligible&=np.min(B.top//k,axis=1)>=2
  def block(ii,jj):
   if not len(ii)or not len(jj):return np.empty(0,dtype=np.intp),np.empty(0,dtype=np.intp)
   mask=np.all((A.lo[ii,None,:]<=B.hi[jj][None,:,:]+TOL)&(B.lo[jj][None,:,:]<=A.hi[ii,None,:]+TOL),axis=2)
   i,j=np.nonzero(mask)
   return ii[i],jj[j]
  # The two disjoint masks together are exactly
  # A.valid & B.valid & (A.changed | B.changed) & eligible_B.
  i0,j0=block(np.flatnonzero(A.valid&A.changed),np.flatnonzero(eligible))
  i1,j1=block(np.flatnonzero(A.valid&~A.changed),np.flatnonzero(eligible&B.changed))
  i=np.concatenate((i0,i1));j=np.concatenate((j0,j1))
  if len(i):
   order=np.lexsort((j,i));i=i[order];j=j[order]
  # All remaining code is byte-for-byte the same SAT and old triangle
  # decision logic as existing exact kernel's new_pairs.
  if same and len(i):
   keep=i<j;keep&=~np.any(A.top[i,:,None]==B.top[j,None,:],axis=(1,2));i=i[keep];j=j[keep]
  if not len(i):return np.empty((0,2),dtype='i4'),0
  new=sat(A.tri[i],B.tri[j]);i=i[new];j=j[new];n=len(i)
  if not n:return np.empty((0,2),dtype='i4'),0
  a=A.old[A.top[i]];b=B.old[B.top[j]]
  valid=(np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>EPS)&(np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1)>EPS)
  old=np.zeros(len(i),dtype=bool);old[valid]=sat(a[valid],b[valid])
  return np.column_stack((i[~old],j[~old])).astype('i4'),n
 K['new_pairs']=new_pairs
def anchors_exact(centres,stations):
 """Identical source unfiltered station count and insertion order;
 the original independent scalar at() arithmetic is vectorized per
 actual owning axis, with the same multiply/add order and float64.
 """
 out=[]
 for i,ss in stations.items():
  if i not in centres:continue
  c=centres[i]
  v=np.asarray(ss,dtype='f8')*(len(c)-1)
  j=np.minimum(len(c)-2,v.astype(np.intp))
  out.append(c[j]*(1-v+j)[:,None]+c[j+1]*(v-j)[:,None])
 return np.concatenate(out).astype('f8',copy=False)if out else np.asarray([],dtype='f8')
def shell_subset_exact(shellminmax,x,y,parent):
 """Every original root point receives the original shell test. Only
 re-use a value at precisely unchanged coordinates with exactly the
 same parent mesh and fan computations. Every genuinely moved point
 receives both original candidate shell tests, in old point order.
 """
 p0,p1=shellminmax(x,parent)
 m=np.any(x!=y,axis=1);q0=p0.copy();q1=p1.copy()
 if m.any():q0[m],q1[m]=shellminmax(y[m],parent)
 return p0,p1,q0,q1
