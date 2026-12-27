#!/usr/bin/env python3
"""Fagus arm00 age-specific living collar, independent of fixed mature-hole
center. Exact accepted newborn retained. Later cambium follows actual existing
shaft centerline on measured stem patch; widening and bounded seat transport
with physical endpoint correction. No other branch/owner/clock change.
"""
import numpy as np
from copper_fagus_true_juvenile_aperture_search_v11 import JuvenileSocket
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
def need(c,m):
 if not c:raise RuntimeError(m)
def unit(x):return x/max(float(np.linalg.norm(x)),1e-15)
def ease(x):
 x=float(np.clip(x,0.,1.));return x*x*(3.-2.*x)
def cap(v,m):
 a=float(np.linalg.norm(v));return v if a<=m else v*(m/max(a,1e-15))
def shoulder(x,L,tree,k):
 B=JuvenileSocket(x,L,tree,k)
 return max(float(np.linalg.norm(x[r].astype(float)-x[r].astype(float).mean(0),axis=1).mean()/B.BR) for r in B.B.rows)
class Arm00AgeBridge:
 def __init__(self,L,tree,base_birth,prior_birth,weight):
  self.L=L;self.tree=tree;self.k='arm/00';self.weights=weight;B=JuvenileSocket(base_birth,L,tree,self.k);self.birthR=B.BR;self.scope=B.scope;self.local=B.local;need(self.birthR>.001,'actual selected old first shaft radius')
  self.birthMove=float(np.linalg.norm(prior_birth[B.rigid].astype(float)-base_birth[B.rigid].astype(float),axis=1).max())
 def apply(self,old,prior,fr,param):
  # Preserve actual locally accepted f96 birth and existing prebirth key;
  # preserve exact late body when original proportional shoulder is reached.
  if fr<=96 or self.weights.get(fr,0.)<=0.:return prior.copy(),None
  w=self.weights[fr];align,ratio_gain,shiftcap,curvature=param
  x=prior.copy();x[self.scope]=old[self.scope];B=JuvenileSocket(x,self.L,self.tree,self.k);A=B.B
  need(np.array_equal(B.scope,self.scope),'actual one fixed arm00 indexed scope')
  R=B.BR;g=ease((R/self.birthR-1.)/4.);oldCenter=B.childcenter;axis=B.childtangent
  # Closest physically measured host patch location to old real branch axis,
  # not a fixed geometric hole center. Choose on actual existing stem grid
  # by bounded local patch search, preserving patch material order.
  lo=B.hostuv.min(0);hi=B.hostuv.max(0);uv=np.asarray([(s,t) for s in np.linspace(lo[0],hi[0],13) for t in np.linspace(lo[1],hi[1],13)],float)
  xyz=A.patch(uv);dv=xyz-oldCenter;perp=dv-(dv@axis)[:,None]*axis
  # Mild center preference resolves radial symmetric equal-distance choices.
  centerPenalty=np.linalg.norm((uv-A.center)/(hi-lo),axis=1)*R*.04;rank=np.linalg.norm(perp,axis=1)+centerPenalty;best=uv[int(np.argmin(rank))]
  targetRatio=1.35+ratio_gain*g
  ob=max(.25,float(axis@A.normal));target=R*targetRatio*np.asarray([min(2.,1/np.sqrt(ob)),1.])
  targetScale=np.minimum(1.,target/B.semiaxes);scale=1.-w*(1.-targetScale)
  margin=(hi-lo)*scale*.5;center=np.clip(A.center+(best-A.center)*align*g*w,lo+margin,hi-margin)
  mapped=center[None,:]+(B.hostuv-A.center[None,:])*scale[None,:]
  need(np.all(mapped>=lo-1e-9) and np.all(mapped<=hi+1e-9) and np.all(scale>0.),'actual monotone projected host material patch')
  # New aperture and seat measure actual local stem skin and child tangent.
  Q=A.patch(center[None,:])[0]
  h0=A.patch((center+np.asarray([.005,0.]))[None,:])[0]-A.patch((center-np.asarray([.005,0.]))[None,:])[0]
  h1=A.patch((center+np.asarray([0.,.005]))[None,:])[0]-A.patch((center-np.asarray([0.,.005]))[None,:])[0]
  N=unit(np.cross(h0,h1));N=N if float(N@A.normal)>0 else -N;need(float(N@A.normal)>0.,'actual outward measured current host tissue direction')
  desired=Q+N*(.25*R)+axis*(.50*R);delta=(desired-oldCenter)*w
  axial=axis*float(delta@axis);lateral=delta-axial
  # Keep established branch on its growing original axis. Actual measured
  # shaft thickness, not fixed newborn offset, bounds the transport.
  latmax=.25*R*w;shift=cap(axial+cap(lateral,latmax),max(self.birthMove,shiftcap*R)*w)
  y=x.copy();y[B.hostids]=A.patch(mapped).astype('<f4');y[B.rigid]=(x[B.rigid].astype(float)+shift).astype('<f4')
  C=FagusSurfaceBridge(self.L,self.k,y);E=C.E;D=C.B;chord=E-D;travel=np.linalg.norm(chord,axis=1);tangent=chord-N[None,:]*(chord@N)[:,None]
  C0=D+curvature*tangent+N[None,:]*(.015*R);C1=E-C.child*travel[:,None]*curvature
  # Retain original cambial residual as age retires. Endpoint displacements
  # are explicitly carried into both existing transition rings before
  # gradually blending to a fair current measured saddle, not a welded pipe.
  for j,rr in enumerate(C.rows):
   z=(j+1)/3.;u=1-z;fair=u**3*D+3*u*u*z*C0+3*u*z*z*C1+z**3*E
   carried=x[rr].astype(float)+u*(D-A.B)+z*(E-A.E)
   y[rr]=(carried+(fair-carried)*w).astype('<f4')
  outside=np.ones(len(y),bool);outside[self.scope]=False;need(np.array_equal(y[outside],prior[outside]),'all other four original branch birth geometry and complete roots exact')
  centerAfter=y[B.b:B.b+B.n].astype(float).mean(0)
  result={'frame':fr,'actualCorrectionWeight':w,'actualOriginalShaftRadiusM':R,'actualOriginalBirthShaftRadiusM':self.birthR,'actualRelativeShaftGrowth':R/self.birthR,'actualGrowthProgress':g,'actualTargetApertureRatio':targetRatio,'actualOriginalShoulderShaftRatio':shoulder(x,self.L,self.tree,self.k),'actualNewShoulderShaftRatio':shoulder(y,self.L,self.tree,self.k),'actualOriginalHostPatchMaterialCenter':A.center.tolist(),'actualClosestBranchAxisHostMaterialCenter':best.tolist(),'actualNewHostMaterialCenter':center.tolist(),'actualHostMaterialScale':scale.tolist(),'actualCoherentSubtreeShiftWorldM':shift.tolist(),'actualSubtreeShiftM':float(np.linalg.norm(shift)),'actualLateralShiftM':float(np.linalg.norm(shift-axis*(shift@axis))),'actualOriginalShaftCenterSignedNormalDistanceM':float((oldCenter-Q)@N),'actualNewShaftCenterSignedNormalDistanceM':float((centerAfter-Q)@N),'actualCurrentShaftNormalAngleDot':float(axis@N),'actualMaterialBridgeCurvature':curvature}
  return y,result
