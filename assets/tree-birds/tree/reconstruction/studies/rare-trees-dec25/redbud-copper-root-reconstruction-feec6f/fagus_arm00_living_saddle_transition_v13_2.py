#!/usr/bin/env python3
"""Distinct Fagus arm00 physical ring-only correction after actual age-motion
candidate negative. Keep true current source host material points and actual
branch owner's shaft/whole subtree exact. Grow the *accepted preceding
cambial saddle residual* between actual same indexed endpoints, smoothly
transported with measured branch frame and real shaft radius. No new socket
or actor motion, no topology changes.
"""
import numpy as np
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
def need(c,m):
 if not c:raise RuntimeError(m)
def unit(v):return v/max(float(np.linalg.norm(v)),1e-15)
def basis(B):
 # Actual established branch axis and host outward normal determine frame.
 # When nearly radial, stable original host-boundary edge defines tangent.
 X=unit(B.child.mean(0));s=np.cross(X,B.normal)
 if np.linalg.norm(s)<1e-5:s=np.cross(X,B.B[1]-B.B[0])
 Y=unit(s);Z=unit(np.cross(X,Y));return np.stack((X,Y,Z),axis=1)
class Arm00LivingSaddle:
 def __init__(self,L,accepted,accepted_frame=111.):
  self.L=L;self.k='arm/00';self.ref=FagusSurfaceBridge(L,self.k,accepted);self.scope=self.ref.scope;self.refR=self.ref.R;self.refBasis=basis(self.ref);self.accepted_frame=accepted_frame
  self.res=[]
  for j,t in enumerate((1/3.,2/3.)):
   chord=(1-t)*self.ref.B+t*self.ref.E;self.res.append((self.ref.old[j]-chord)@self.refBasis)
  self.res=np.asarray(self.res);need(np.isfinite(self.res).all(),'actual accepted earlier cambial saddle residual finite')
 def apply(self,x,param):
  B=FagusSurfaceBridge(self.L,self.k,x);need(np.array_equal(B.scope,self.scope),'actual fixed original arm00 ring topology')
  residual_gain,shift_t,normal_swell,ring_smooth=param;C=basis(B);scale=float(np.clip(B.R/self.refR,.65,1.7));y=x.copy()
  # Two true shared indexed endpoint layers always fixed. The ring shape
  # grows from actual accepted preceding tissue, not a fixed collar cone.
  for j,t in enumerate((1/3.+shift_t,2/3.-shift_t)):
   chord=(1-t)*B.B+t*B.E;r=self.res[j]
   if ring_smooth:r=(1-ring_smooth)*r+ring_smooth*(np.roll(r,1,axis=0)+np.roll(r,-1,axis=0))*.5
   transport=(r@C.T)*scale*residual_gain
   surf=chord+transport+B.normal[None,:]*(normal_swell*B.R*4*t*(1-t));y[B.rows[j]]=surf.astype('<f4')
  outside=np.ones(len(x),bool);outside[self.scope]=False;need(np.array_equal(x[outside],y[outside]),'all original host, owner shaft, subtree, four other branches and roots exact')
  delta=np.linalg.norm(y[self.scope].astype(float)-x[self.scope].astype(float),axis=1)
  def ratio(q):return max(float(np.linalg.norm(q[r].astype(float)-q[r].astype(float).mean(0),axis=1).mean()/B.R) for r in B.rows)
  return y,{'actualAcceptedPriorShaftRadiusM':self.refR,'actualCurrentShaftRadiusM':B.R,'actualMeasuredResidualGrowthScale':scale,'actualOriginalHeldShoulderShaftRatio':ratio(x),'actualNewShoulderShaftRatio':ratio(y),'actualMaximumExistingTransitionMovementM':float(delta.max()),'actualMeanExistingTransitionMovementM':float(delta.mean()),'actualAllOwnerShaftAndHostCoordinatesExact':True}
