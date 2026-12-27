"""Physically shorten bare juvenile distal shoot without moving protected
material seats or existing cambial collars. Source primitive only.
No woody root movement, no new biology clocks. Operates on actual saved
indexed radial ring arrays, not analytic re-created tubes. A candidate is
not eligible until the separate exact active/actor/shared-collar/contact/
chronology proof passes; conditional hidden collar case prohibited here.
"""
import math
import numpy as np
def unit(v):return np.asarray(v,float)/max(float(np.linalg.norm(v)),1e-15)
def shortest_rotation(a,b):
 a=unit(a);b=unit(b);v=np.cross(a,b);c=float(a@b);s=float(v@v)
 if s<1e-24:
  if c<0:raise RuntimeError('measured source local tangent flips')
  return np.eye(3)
 x,y,z=v;K=np.array(((0,-z,y),(z,0,-x),(-y,x,0)))
 R=np.eye(3)+K+K@K*((1-c)/s)
 if np.max(np.abs(R@R.T-np.eye(3)))>1e-10 or abs(np.linalg.det(R)-1)>1e-10:raise RuntimeError('actual local measured tangent transport')
 return R
def smooth(u):return u*u*(3-2*u)
def remap_actual_indexed_rings(original,strict_protected_index,requested_shortening_m):
 """Preserve every point through strict ring (inclusive) bit-for-bit.
 Move only later original distal ring centers along real source polyline.
 Cross section radii/original bark shape offsets rigidly transported with
 actual local centerline tangent. No source point count/topology change.
 Return candidate and exact physical geometry effects; not contact proof.
 """
 a=np.asarray(original,dtype='<f4');x=a.astype(float);m,n,_=x.shape;lock=int(strict_protected_index)
 if not (0<=lock<m):raise ValueError('protected ring index')
 z=x.mean(1);arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(z,axis=0),axis=1))];free=float(arc[-1]-arc[lock]);short=float(requested_shortening_m)
 if not 0<=short<=.55*free+1e-14:raise ValueError('bounded monotone real distal shortening')
 if short<=1e-12 or free<1e-8 or m-lock<4:return a.copy(),{'actualProtectedPrefixExact':True,'actualChangedOriginalDistalRows':0,'actualShorteningM':0.,'actualOriginalFreeArcM':free}
 u=(arc[lock:]-arc[lock])/free;target=arc[lock:]-short*smooth(u)
 if not (np.diff(target)>0).all():raise ValueError('monotonic remap of actual distal ring stations')
 tang=np.asarray([unit(z[min(i+1,m-1)]-z[max(0,i-1)]) for i in range(m)])
 new=a.copy();new_centers=z.copy();target_centers=z.copy();pre=x.copy()
 for ii in range(lock+1,m):
  at=target[ii-lock];j=max(lock,min(m-2,int(np.searchsorted(arc,at,side='right')-1)));w=float(np.clip((at-arc[j])/max(arc[j+1]-arc[j],1e-15),0,1))
  c=(1-w)*z[j]+w*z[j+1];d=unit((1-w)*tang[j]+w*tang[j+1]);R=shortest_rotation(tang[ii],d)
  target_centers[ii]=c;pre[ii]=c+(x[ii]-z[ii])@R.T;new[ii]=pre[ii].astype('<f4');new_centers[ii]=new[ii].astype(float).mean(0)
 if not np.array_equal(new[:lock+1],a[:lock+1]):raise RuntimeError('actual exact old protected prefix')
 oldrad=np.linalg.norm(x-z[:,None,:],axis=2);newrad=np.linalg.norm(new.astype(float)-new_centers[:,None,:],axis=2);err=float(np.max(np.abs(oldrad-newrad)))
 # Native float32 output can round by an ulp; no intentional radial change.
 if err>2e-6:raise RuntimeError('actual original ring radial transport too large')
 # Actual coordinate target on source old piecewise polyline is exact.
 # New resampled ring-center chord length is a *different* measured
 # geometric quantity; source diagnostic reproduced original .3035/.4957
 # mm missed source bends. Compare to independent geometric prediction
 # with only the actual observed IEEE center rounding arc bound.
 oldarc=float(arc[-1]);newarc=float(np.linalg.norm(np.diff(new_centers,axis=0),axis=1).sum());disc=oldarc-newarc
 expected=float(np.linalg.norm(np.diff(target_centers,axis=0),axis=1).sum());e=np.linalg.norm(new_centers-target_centers,axis=1)
 bound=float(np.sum(e[:-1]+e[1:]))+np.finfo(float).eps*max(1.,oldarc)*len(z)*8
 ulp=np.abs(np.spacing(np.abs(new))).astype(float)/2;rounding=np.abs(new.astype(float)-pre)
 if not np.all(rounding<=ulp+np.finfo(float).tiny):raise RuntimeError('actual exact IEEE float32 coordinate round-off')
 if abs(float(target[-1])-(oldarc-short))>math.ulp(oldarc)*2:raise RuntimeError('actual original arc-coordinate request exact')
 if not (abs(newarc-expected)<=bound and float(target[-1])-expected>=-bound and disc>=short*.80 and disc>0):raise RuntimeError('actual exact measured discrete chord shortening prediction or IEEE bound failed')
 return new,{'actualProtectedPrefixExact':True,'actualChangedOriginalDistalRows':int(np.count_nonzero(np.any(new!=a,axis=2))),'actualShorteningM':disc,'actualRequestedArcCoordinateTravelReductionM':short,'actualExpectedDiscreteMappedChordLengthM':expected,'actualExpectedGeometricChordShortcutM':float(target[-1])-expected,'actualMeasuredVsExpectedChordLengthResidualM':abs(newarc-expected),'actualDerivedFloat32CenterRoundingArcErrorBoundM':bound,'actualOriginalFreeArcM':free,'actualMaximumRadialTransportFloat32ErrorM':err,'actualMinimumTargetAxialSpacingM':float(np.min(np.diff(target))),'actualMaximumOriginalPointShiftM':float(np.max(np.linalg.norm(new.astype(float)-x,axis=2)))}
