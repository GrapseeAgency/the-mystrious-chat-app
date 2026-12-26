"""Pure source old-lamina interpolation vs true shared arc.
No Blender, no new scene/clock/actor. Exact old donor basis and target
positions are needed for actual application; current source forecast
replays pinned existing recipe and independently calibrated root ring.
Eased native shape-key correction weights use same existing fold value.
"""
import numpy as np
NSTEP=8
def rodrigues(x,a,th):
 a=np.asarray(a,dtype='f8');a=a/np.linalg.norm(a)
 return np.cos(th)*x+np.sin(th)*np.cross(a[None,:],x)+(1.-np.cos(th))*((x@a)[:,None]*a)
def groups(P,N):
 """Stable actual original source donor vertex groups. The central
 rachis and subsequent pinna tubes retain their exact native positions."""
 out=[(0,20,'central',0,0,0)]
 start=20
 for i in range(P):
  for ss in (-1,1):
   p=start;out.append((p,12,'pinna',i,ss,p));start+=12
   for j in range(N):
    for k in (-1,1):
     out.append((start,7,'blade',j,k*(-1 if ss<0 else 1),p));start+=7
 return out,start
def field(b,q,P,N,scale):
 """Use actual original endpoint arrays once root's exact stock readback
 has proved their old hashes; p0 each blade invariant and rotation fit in
 the original unbroadened source metric. Preserve the existing anisotropic
 donor broadening; do not pretend its world-space metric is isotropic.
 For tiny genuine float32 endpoint residuals, a proportional residual
 ensures exactly continuous old endpoint. No changed non-blade vertices.
 """
 b=np.asarray(b,dtype='f8');q=np.asarray(q,dtype='f8');scale=np.asarray(scale,dtype='f8')
 G,n=groups(P,N);assert b.shape==q.shape==(n,3)
 C=np.zeros((NSTEP+1,n,3),dtype='f8');rows=[];maxr=0.
 for i,(start,count,kind,j,s,p) in enumerate(G):
  B=b[start:start+count];Q=q[start:start+count]
  if kind!='blade':
   assert np.array_equal(B,Q);continue
  assert np.array_equal(B[0],Q[0])
  path=(b[p:p+12]/scale).reshape(3,4,3).mean(1);a=path[-1]-path[0];a[2]=0.;a/=np.linalg.norm(a)
  angle=.82*s*(.86+.10*np.sin(j));anchor=B[0];relative=(B-anchor)/scale
  R0=rodrigues(relative,a,angle)*scale+anchor;res=Q-R0;maxr=max(maxr,float(np.max(abs(res))));assert np.max(abs(res))<2.e-7
  for k in range(1,NSTEP):
   t=k/NSTEP;target=rodrigues(relative,a,angle*t)*scale+anchor+res*t
   old=B*(1.-t)+Q*t;C[k,start:start+count]=target-old
   # The physical source leaf base is exactly the same endpoint;
   # eliminate only sub-ulp arithmetic roundoff at this fixed point.
   assert np.max(abs(C[k,start]))<2.e-15
   C[k,start]=0.
  assert not np.any(C[:,start]) and np.all(C[0,start:start+count]==0.) and np.all(C[-1,start:start+count]==0.)
  rows.append(dict(group=i,start=start,axis=a.tolist(),angle_rad=angle,measured_native_endpoint_fit_max_abs_m=float(np.max(abs(res)))))
 return G,C,rows,maxr
def value(b,q,C,t,active=None):
 t=float(t);assert 0<=t<=1
 x=t*NSTEP;k=min(NSTEP-1,int(x));f=x-k
 d=(C[k]*(1.-f)+C[k+1]*f)
 if active is not None:d=d*active[:,None]
 return b*(1.-t)+q*t+d
def driver_expression(k):
 assert 0<k<NSTEP
 return 'max(0.0,1.0-abs(fold*8.0-%d.0))'%k
