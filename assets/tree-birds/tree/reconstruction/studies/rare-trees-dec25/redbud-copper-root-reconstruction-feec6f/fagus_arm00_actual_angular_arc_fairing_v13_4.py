#!/usr/bin/env python3
"""Fagus arm00 exact remaining five-coordinate arc, each of two actual
20-point collar rings. Reparameterize only original indices13–17 between
unchanged actual neighbors12 and18 in the measured branch cross-section.
Monotone angular material order, restrained radial/axial Hermite support.
No hidden entire-ring/host/owner/clock change. Strict source test required.
"""
import numpy as np
from fagus_arm00_living_saddle_transition_v13_2 import basis
from copper_fagus_aerial_collar_surface_search_v5 import FagusSurfaceBridge
def need(c,m):
 if not c:raise RuntimeError(m)
def wrap(x):return float(np.arctan2(np.sin(x),np.cos(x)))
def h(x,a,b,m0,m1):
 t=float(x);return (2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b+(t**3-t*t)*m1
def mono(a,b,m0,m1):
 d=float(b-a)
 if abs(d)<1e-14:return 0.,0.
 s0=max(0.,m0/d);s1=max(0.,m1/d);q=np.hypot(s0,s1)
 if q>3.:s0*=3./q;s1*=3./q
 return s0*d,s1*d
class Arm00ArcFairing:
 def __init__(self,L,held):
  self.L=L;B=FagusSurfaceBridge(L,'arm/00',held);need(len(B.rows)==2 and all(len(q)==20 for q in B.rows),'actual original arm00 20-point material rings')
  self.scope=np.r_[B.rows[0][13:18],B.rows[1][13:18]];need(self.scope.tolist()==[213013,213014,213015,213016,213017,213033,213034,213035,213036,213037],'actual recorded 10 remaining local point IDs')
 def apply(self,x,param):
  B=FagusSurfaceBridge(self.L,'arm/00',x);C=basis(B);shape_blend,angular_hermite,radial_hermite,axial_hermite=param;y=x.copy();records=[]
  for j,t in enumerate((1/3.,2/3.)):
   ring=x[B.rows[j]].astype(float);center=(1-t)*B.B.mean(0)+t*B.E.mean(0);v=(ring-center)@C;rho=np.linalg.norm(v[:,1:],axis=1);theta=np.arctan2(v[:,2],v[:,1]);need(min(rho[[11,12,18,19]])>1e-8,'actual original unaffected neighboring radial material anchors')
   # Measured unaffected material order determines correct arc direction.
   # Never reorder indices or recreate a zipper face.
   steps=[wrap(theta[(i+1)%20]-theta[i]) for i in range(20) if i not in range(12,18)]
   direction=1. if np.median(steps)>0 else -1.
   start=theta[12];end=start+direction*((direction*(theta[18]-start))%(2*np.pi));span=end-start
   need(abs(span)>1e-5 and abs(span)<2*np.pi-1e-5,'finite actual anchored angular arc')
   a0=6*wrap(theta[12]-theta[11]);a1=6*wrap(theta[19]-theta[18]);u0,u1=mono(start,end,a0,a1)
   r0,r1=mono(rho[12],rho[18],6*(rho[12]-rho[11]),6*(rho[19]-rho[18]))
   z0,z1=mono(v[12,0],v[18,0],6*(v[12,0]-v[11,0]),6*(v[19,0]-v[18,0]))
   new=[]
   for k in range(13,18):
    u=(k-12)/6.;angle=(1-angular_hermite)*((1-u)*start+u*end)+angular_hermite*h(u,start,end,u0,u1);r=(1-radial_hermite)*((1-u)*rho[12]+u*rho[18])+radial_hermite*h(u,rho[12],rho[18],r0,r1);ax=(1-axial_hermite)*((1-u)*v[12,0]+u*v[18,0])+axial_hermite*h(u,v[12,0],v[18,0],z0,z1)
    local=np.asarray((ax,r*np.cos(angle),r*np.sin(angle)));new.append(center+local@C.T)
   q=np.asarray(new);ids=B.rows[j][13:18];y[ids]=(ring[13:18]+(q-ring[13:18])*shape_blend).astype('<f4')
   actual=(y[B.rows[j][12:19]].astype(float)-center)@C;aa=np.arctan2(actual[:,2],actual[:,1]);ds=np.asarray([direction*wrap(v1-v0) for v0,v1 in zip(aa[:-1],aa[1:])]);records.append({'ring':j+1,'actualUnchangedNeighborVertexIDs':[int(B.rows[j][12]),int(B.rows[j][18])],'actualOriginalAngularSectorSpanRadians':span,'actualMaterialArcDirection':direction,'actualNewMinSignedAngularStepRadians':float(ds.min()),'actualAllNewArcForward':bool(np.all(ds>0.)),'actualOriginalUnchangedSectorEndpointRadiusM':[float(rho[12]),float(rho[18])]})
  outside=np.ones(len(x),bool);outside[self.scope]=False;need(np.array_equal(x[outside],y[outside]),'all unchanged original ring points, host, branch owner, other branches and root exact')
  delta=np.linalg.norm(y[self.scope].astype(float)-x[self.scope].astype(float),axis=1)
  return y,{'actualTenPointArcOnly':True,'actualTwoRingMeasuredSourceArcs':records,'actualMaximumLocalArcMotionM':float(delta.max()),'actualMeanLocalArcMotionM':float(delta.mean()),'actualAllCandidateArcOrderForward':all(r['actualAllNewArcForward'] for r in records)}
