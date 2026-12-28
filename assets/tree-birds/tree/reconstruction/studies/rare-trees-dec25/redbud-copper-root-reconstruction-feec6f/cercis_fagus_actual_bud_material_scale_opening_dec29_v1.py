"""Actual qualified static bud bract material surface, local opening
shape. Preserve every original bud body and actual bract root station.
Each real thin bract pair bends outward around its own original material
root azimuth; the measured existing scale axial length and chart width
set the angle, not a new bud dimension. No new plant actor, no clock or
native claim. Linear closed→opened pose is prospective source only.
"""
import numpy as np
from cercis_fagus_actual_bud_material_scales_dec29_v1 import N,BODY

def opened(V,rows):
 X=np.asarray(V,float);Y=X.copy();G=X[:BODY].reshape(9,N,3);z=G[:,:,2].mean(1);metrics=[]
 def at(U,J):
  i=int(np.clip(np.searchsorted(z,U,side='right')-1,0,len(z)-2));a=float((U-z[i])/(z[i+1]-z[i]));k=int(np.floor(J));b=float(J-k);A=G[i,k%N];B=G[i,(k+1)%N];D=G[i+1,k%N];E=G[i+1,(k+1)%N];return A*(1-b)+B*(b-a)+E*a if b>=a else A*(1-a)+E*b+D*(a-b)
 for r in rows:
  v0,v1=r['actualNewVertexRange'];n=(v1-v0)//2;a0=float(r['actualOriginalRootCenter'][2]);L=float(r['actualOriginalAxialLengthM']);rm=float(np.interp(a0+L*.5,z,np.linalg.norm(G[:,0,:2],axis=1)));width=rm*np.tan(float(r['actualScaleHalfChartWidth'])*2*np.pi/N);angle=float(np.arctan2(width,L));roots=[];errors=[];max_shift=0.
  for i,m in enumerate(r['actualMaterialRows']):
   U,J=m['actualScaleStation'];t=float(np.clip((U-a0)/L,0,1));I=np.asarray([v0+i,v0+n+i]);P=X[I];
   if t<=1e-10:roots.extend(I.tolist());continue
   B=at(a0,J);theta=2*np.pi*J/N;axis=np.asarray((-np.sin(theta),np.cos(theta),0.));b=angle*t*t*(3.-2.*t);D=P-B;Q=B+D*np.cos(b)+np.cross(axis,D)*np.sin(b)+axis*(D@axis)[:,None]*(1-np.cos(b));Y[I]=Q;errors.append(abs(float(np.linalg.norm(Q[1]-Q[0])-np.linalg.norm(P[1]-P[0]))));max_shift=max(max_shift,float(np.linalg.norm(Q-P,axis=1).max()))
  assert np.array_equal(Y[roots],X[roots]);metrics.append({'actualScale':r['scale'],'actualMeasuredScaleAxialLengthM':L,'actualMeasuredScaleHalfWidthM':width,'actualPhysicalOpeningAngleDegrees':float(np.degrees(angle)),'actualRootVertexIDsFixed':roots,'actualLayerThicknessMaxErrorM':max(errors,default=0.),'actualMaxPhysicalDisplacementM':max_shift})
 assert np.array_equal(Y[:BODY],X[:BODY]);return Y,metrics
