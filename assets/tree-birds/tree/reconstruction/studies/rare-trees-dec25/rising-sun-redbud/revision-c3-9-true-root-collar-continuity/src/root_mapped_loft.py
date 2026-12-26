"""Reparameterize actual source root shaft cross-sections to the actual
measured host aperture loop, preserving their source surface envelope and
outer fixed root. This is geometric correspondence, not shader smoothing.
"""
import numpy as np
from root_loft import RootLoftGeometry
from root_collar_fairing import unit
class RootMappedLoft(RootLoftGeometry):
 def mapped_loft(self,k,x,f,clearance,mode,h,c,warp):
  y,info=self.loft(k,x,f,clearance,'cubic',.43,.25,0.)
  if y is None:return None,info
  g=self.roster[k];b,n,t=self.L[k];num=g['localProximalShaftCount'];tube=y[b:b+n*len(t)].astype(float).reshape(-1,n,3);cent=tube.mean(1)
  axis=unit(cent[2]-cent[0]);host=x[g['boundary']].astype(float);z=tube[0]-cent[0];X=unit(z[0]-axis*(z[0]@axis));Y=unit(np.cross(axis,X))
  p=host-host.mean(0);angles=np.arctan2(p@Y,p@X);step=np.arctan2(np.sin(np.roll(angles,-1)-angles),np.cos(np.roll(angles,-1)-angles));total=float(step.sum())
  if abs(total-2*np.pi)>1e-5:return None,{**info,'actualHostProjectedLoopWindingRadians':total,'heldOppositeOrDegeneratePhysicalHostAngularLoop':True}
  # Strictly increasing actual measured angular perimeter progression.
  positive=np.maximum(step,.0025);positive*=2*np.pi/positive.sum()
  fitted=np.r_[0.,np.cumsum(positive)]+float(angles[0]);idx=np.arange(n)*len(host)/n
  j=idx.astype(int);frac=idx-j;target=fitted[j]*(1-frac)+fitted[j+1]*frac;orig=np.arange(n)*2*np.pi/n
  arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))];fade=(1-np.clip(arc[:num]/arc[num],0,1))**2*(1+2*np.clip(arc[:num]/arc[num],0,1))
  # Each resulting ring point lies on the original translated ring's
  # piecewise-linear true cross-section, not a newly scaled cylinder.
  for i in range(num):
   theta=orig+(target-orig)*fade[i]*warp;u=np.mod(theta/(2*np.pi)*n,n);q=u.astype(int);t0=(u-q)[:,None];v=tube[i];y[b+i*n:b+(i+1)*n]=(v[q]*(1-t0)+v[(q+1)%n]*t0).astype('<f4')
  B,old1,old2,end,T,N,child,dist,edge=self.derive(k,y,f);baseStem,ns,ts=self.L['stem'];stem=x[baseStem:baseStem+ns].astype(float).mean(0);rad=host.mean(0)-stem;rad[2]=0.;rad=unit(rad);pb=B@rad;pe=end@rad;gap=pe-pb
  if np.min(gap)<=1e-9:return None,{**info,'heldNonmonotoneAxialGap':True,'minGapM':float(gap.min())}
  def clamp(v,lo,hi):
   p=v@rad;return v+(np.clip(p,lo,hi)-p)[:,None]*rad
  if mode=='linear':
   A=B+(end-B)/3.;B2=B+2.*(end-B)/3.
  elif mode=='cubic':
   p0=clamp(B+T*np.minimum(h*dist,np.maximum(.32*dist,1.15*edge))+N*.005*dist,pb,pb+.36*gap)
   p1=clamp(end-child*c*dist,pb+.54*gap,pe-.035*gap)
   def fun(t):return (1-t)**3*B+3*(1-t)**2*t*p0+3*(1-t)*t*t*p1+t**3*end
   A,B2=fun(1./3.),fun(2./3.)
  elif mode=='two-ring':
   A=clamp(B+T*np.minimum(h*dist,np.maximum(.12*dist,.68*edge))+N*.01*dist,pb+.025*gap,pb+.38*gap);B2=clamp(end-child*c*dist,pb+.55*gap,pe-.045*gap)
  else:raise ValueError(mode)
  y[g['first']]=A.astype('<f4');y[g['second']]=B2.astype('<f4')
  return y,{**info,'actualHostProjectedLoopWindingRadians':total,'actualHostAngularStepsWithPhysicalNonmonotonicity':int(np.count_nonzero(step<=0.)),'actualCorrectionAngularWarpFraction':warp,'actualMinimumMonotoneRootTravelM':float(gap.min())}
