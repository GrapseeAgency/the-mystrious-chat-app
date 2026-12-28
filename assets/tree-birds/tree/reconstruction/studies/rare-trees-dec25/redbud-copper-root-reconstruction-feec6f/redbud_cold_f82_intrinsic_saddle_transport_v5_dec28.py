"""Preserve actual original cambial transition tissue under altered endpoint
geometry, rather than replace it with a generic cubic. Only the existing
two transition rings move; each original circumferential correspondence
retains its longitudinal position and transverse curvature under the
shortest rotation of its measured boundary-to-shaft chord. The new actual
fixed endpoints remain exact. Strict finite/local contact gate required.
"""
import numpy as np

def unit(a):
 n=float(np.linalg.norm(a))
 if n<1e-14:raise ValueError('original physical chord collapsed')
 return a/n

def rot(a,b):
 a=unit(a);b=unit(b);v=np.cross(a,b);c=float(a@b);s=float(v@v)
 if s<1e-24:
  if c<0:raise ValueError('actual endpoint chord reversal unsupported')
  return np.eye(3)
 x,y,z=v;K=np.array(((0,-z,y),(z,0,-x),(-y,x,0)))
 R=np.eye(3)+K+K@K*((1-c)/s)
 if abs(np.linalg.det(R)-1)>1e-9 or np.max(np.abs(R@R.T-np.eye(3)))>1e-9:raise ValueError('not a physical proper rotation')
 return R

def actual_intrinsic_saddle(raw,cogrowth,local_station,weight=1.):
 """Transport original genuine two ring tissue with unchanged new endpoints.
 Weight is restricted to a convex homotopy from the exact already saved
 co-grown geometry to the measured intrinsic transport; no search over
 invented ring bulges or arbitrary vertices. All other existing rows exact.
 """
 a=np.asarray(raw,dtype='<f4');x=np.asarray(cogrowth,dtype='<f4');s=np.asarray(local_station,int)
 if a.shape!=x.shape or s.shape!=(72,) or not 0<=weight<=1.:raise ValueError('exact f82 cold station and convex weight required')
 bd=s[:16];rr=s[16:48].reshape(2,16);sh=s[48:60]
 if len(set(s))!=72:raise ValueError('original station roster')
 def zipper_endpoint(g):
  r=g[sh].astype(float);u=np.arange(16)*12/16;j=u.astype(int);f=(u-j)[:,None]
  return r[j]*(1-f)+r[(j+1)%12]*f
 A=a[bd].astype(float);B=x[bd].astype(float);E=zipper_endpoint(a);F=zipper_endpoint(x);old=a[rr].astype(float)
 target=np.empty_like(old)
 for i in range(16):
  d=E[i]-A[i];e=F[i]-B[i];D=float(np.linalg.norm(d));L=float(np.linalg.norm(e));u=unit(d);v=unit(e);Q=rot(d,e)
  for k in range(2):
   q=old[k,i]-A[i];t=float(q@u)/D;side=q-(q@u)*u
   # Preserve intrinsic longitudinal fraction and physical transverse
   # curvature exactly under the changed endpoint chord. No new radial
   # flare; no invented zero/negative tissue offset.
   target[k,i]=B[i]+t*L*v+Q@side
 out=x.copy();out[rr]=((1-weight)*x[rr].astype(float)+weight*target).astype('<f4')
 outside=np.ones(len(x),bool);outside[rr.ravel()]=False
 if not np.array_equal(out[outside],x[outside]):raise RuntimeError('outside existing cambial rings changed')
 return out,{'weight':float(weight),'originalRowsPreserved':int(outside.sum()),'actualTouchedTransitionRows':int(np.count_nonzero(np.any(out[rr]!=x[rr],axis=2))),
             'actualOriginalChordLengthsM':np.linalg.norm(E-A,axis=1).tolist(),'actualCoGrowthChordLengthsM':np.linalg.norm(F-B,axis=1).tolist(),
             'maxDisplacementM':float(np.linalg.norm(out[rr].astype(float)-x[rr].astype(float),axis=2).max())}
