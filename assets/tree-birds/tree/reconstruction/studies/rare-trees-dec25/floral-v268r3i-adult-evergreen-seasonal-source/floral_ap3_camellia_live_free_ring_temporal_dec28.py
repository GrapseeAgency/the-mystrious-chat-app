"""Actual live Cam free-shaft point coordinates evaluated at physical
source dates rather than sparse animation-key interpolation. Keep first
five actual native collar ring coordinates unchanged, rigidly align exact
source free geometry to existing current ring4. No extra early tissue.
Monotonic envelope may only shorten actual source free-shaft overshoot.
"""
import numpy as np
def align(exact_rings,native_rings,protected=4):
 A=np.asarray(exact_rings);N=np.asarray(native_rings);P=N.copy()
 a=A[protected].mean(0);b=N[protected].mean(0);x=A[protected]-a;y=N[protected]-b
 u,_,vt=np.linalg.svd(x.T@y);R=vt.T@u.T
 if np.linalg.det(R)<0:vt[-1]*=-1;R=vt.T@u.T
 assert abs(np.linalg.det(R)-1)<1e-9
 P[protected+1:]=(A[protected+1:]-a)@R.T+b
 return P
def active_arc(rings,cap):
 return float(np.linalg.norm(np.diff(np.asarray(rings).mean(1)[:cap+1],axis=0),axis=1).sum())
def shorten(rings,cap,desired,protected=4):
 P=np.asarray(rings);C=P.mean(1);old=active_arc(P,cap);D=np.zeros_like(C)
 if cap<=protected or old-desired<1e-10:return P.copy(),D,old
 arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];weight=np.clip((arc-arc[protected])/.02,0.,1.);weight=weight*weight*(3-2*weight)
 delta=-(C-C[protected])*weight[:,None];delta[:protected+1]=0;delta[cap+1:]=delta[cap]
 def measure(a):return float(np.linalg.norm(np.diff((C+a*delta)[:cap+1],axis=0),axis=1).sum())
 if measure(.8)>desired:return P.copy(),D,old
 lo,hi=0.,.8
 for _ in range(55):
  mid=(lo+hi)/2
  if measure(mid)>desired:lo=mid
  else:hi=mid
 D=delta*hi;return P+D[:,None,:],D,measure(hi)
