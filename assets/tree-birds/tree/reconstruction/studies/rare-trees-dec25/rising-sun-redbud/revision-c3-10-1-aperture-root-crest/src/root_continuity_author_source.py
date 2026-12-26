"""Source-only real root collar integration; exact indexed root and host.
The reviewed physical source policy fixes only local root transition and
proximal shaft surface. Existing trunk, outer rooted system, every other
axis, actual station owners, clock and all other rest geometry are exact.
"""
import numpy as np
from root_mapped_loft import RootMappedLoft
def radius(L,k,x):
 b,n,t=L[k];v=x[b:b+n].astype(float);return float(np.max(np.linalg.norm(v-v.mean(0),axis=1)))
def smooth(t):return float(np.clip(t,0.,1.)**2*(3.-2.*np.clip(t,0.,1.)))
class RootPlateContinuity:
 def __init__(self,a,L,faces,mature,policy,threshold,mapped_roots):
  self.g=RootMappedLoft(a,L,faces);self.L=L;self.policy=policy;self.threshold=float(threshold);self.mapped_roots=set(mapped_roots)
  assert set(policy)==set(self.g.roots) and self.mapped_roots<=set(policy)
  self.ref={k:radius(L,k,mature) for k in policy}
  self.moved=np.unique(np.concatenate([g['moved'] for g in self.g.roster.values()]))
  self.outside=np.ones(len(mature),bool);self.outside[self.moved]=False
  assert len(self.moved)==sum(len(g['moved']) for g in self.g.roster.values())
 def apply(self,x,f):
  y=x.copy();weights={}
  for k in sorted(self.policy):
   g=self.g.roster[k];w=smooth((radius(self.L,k,x)/self.ref[k]-self.threshold)/(1.-self.threshold));weights[k]=w
   if w<=0.:continue
   p,info=(self.g.mapped_loft(k,x,f,*self.policy[k]) if k in self.mapped_roots else self.g.loft(k,x,f,*self.policy[k]))
   assert p is not None,'exact physical root loft source policy cannot fall back'
   idx=g['moved'];y[idx]=((1.-w)*x[idx].astype(float)+w*p[idx].astype(float)).astype('<f4')
  assert np.array_equal(x[self.outside],y[self.outside])
  return y,weights
