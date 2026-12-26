"""Pure physically measured aerial branch-to-stem loft candidate.
No topology change. Redistributes only proximal original shaft rings
before the first unchanged shared child ring and existing collar rings.
No authored organs moved in this pilot; their actual coupled support must
be separately solved before any source edition may be accepted."""
import numpy as np
from root_collar_fairing import unit,normal
from primary_aerial_geometry import PrimaryAerialGeometry

def smooth1(x):x=np.clip(x,0.,1.);return x*x*(3-2*x)
def rot(v,A,B):
 c=float(np.clip(A@B,-1,1));ax=np.cross(A,B);s=float(np.linalg.norm(ax))
 if s<1e-11:
  assert c>0;return v.copy()
 ax/=s
 return v*c+np.cross(ax,v)*s+np.sum(v*ax,axis=1)[:,None]*ax*(1-c)
def bezier(control,u):
 a,b,c,d=control;u=np.asarray(u,float).reshape(-1,1);v=1-u
 return v**3*a+3*v*v*u*b+3*v*u*u*c+u**3*d
def tangent(control,u):
 a,b,c,d=control;u=np.asarray(u,float).reshape(-1,1);v=1-u
 return unit(v*v*(b-a)+2*v*u*(c-b)+u*u*(d-c))

class Candidate(PrimaryAerialGeometry):
 def loft(self,k,x,f,alpha=.75,extent=.015,curvea=.27,curveb=.34,warp=1.,bridge=.33,shape='cubic'):
  g=self.roster[k];b,n,t=self.L[k];tube,cent,B,haxis,rad,branch,norm,H0,arc,num=self.physical(k,x,f)
  # Branch departure should follow the actual host aperture outward direction
  # before turning back toward the old, protected higher branch. This is
  # a real basal saddle and rising branch, not an independent tube inside
  # the host. Both endpoint ring shapes, donor dimensions and distant
  # shared child intersections are protected.
  d0=unit(alpha*rad+(1-alpha)*branch);d1=unit(cent[num+1]-cent[num-1]);r=float(np.linalg.norm(tube[0]-cent[0],axis=1).max())
  orig_axis=normal(tube[0]);orig_axis=orig_axis if orig_axis@branch>0 else -orig_axis
  offs=rot(tube[0]-cent[0],orig_axis,d0);support=float((H0@rad).max())
  req=max(0.,support+r*extent-float(((offs+cent[0])@rad).min()));start=cent[0]+rad*req
  end=cent[num];span=np.linalg.norm(end-start)
  if span<r*.5 or req>arc[num]*.55:return None,{'heldInsufficientRealProximalBranchExtent':True,'requiredM':req,'originalProximalArcM':float(arc[num])}
  control=np.array((start,start+d0*(span*curvea),end-d1*(span*curveb),end));u=arc[:num]/arc[num];nc=bezier(control,u);nt=tangent(control,u)
  # Avoid geometrically reversed ring procession.
  test=bezier(control,np.r_[u,1.]);dj=np.diff(test,axis=0);dots=np.sum(dj*nt,axis=1)
  if dots.min()<=1e-8:return None,{'heldReversedPhysicalProximalRingProcession':True,'minimumForwardM':float(dots.min())}
  R=[]
  for i in range(num):
   oldt=normal(tube[i]);old_d=unit(cent[min(i+1,len(cent)-1)]-cent[max(0,i-1)]);oldt=oldt if oldt@old_d>0 else -oldt
   # Rotate original real irregular cross section towards actual new local
   # advancing axis; fading preserves exact old protected material.
   blend=1.-smooth1(u[i]);newt=unit(blend*nt[i]+(1-blend)*oldt)
   R.append(nc[i]+rot(tube[i]-cent[i],oldt,newt))
  R=np.asarray(R,float)
  # Match actual aperture points to monotonically ordered physical cross
  # sections, starting at source host perimeter's actual angular station.
  X=unit(R[0,0]-R[0].mean(0));X=unit(X-d0*(X@d0));Y=unit(np.cross(d0,X));v=B-B.mean(0)
  angle=np.arctan2(v@Y,v@X);steps=np.arctan2(np.sin(np.roll(angle,-1)-angle),np.cos(np.roll(angle,-1)-angle));wind=float(steps.sum())
  if abs(wind-2*np.pi)>1e-5:return None,{'heldActualApertureAngularWindingMismatch':True,'sourceProjectedWindingRadian':wind}
  step=np.maximum(steps,.002);step*=2*np.pi/step.sum();fitted=np.r_[0.,np.cumsum(step)]+float(angle[0]);m=len(B);q=np.arange(n)*m/n;j=q.astype(int);s=q-j;target=fitted[j]*(1-s)+fitted[j+1]*s;old=np.arange(n)*2*np.pi/n
  for i in range(num):
   blend=(1.-smooth1(u[i]))*warp;theta=old+(target-old)*blend;rr=np.mod(theta/(2*np.pi)*n,n);jj=rr.astype(int);sf=(rr-jj)[:,None];R[i]=R[i,jj]*(1-sf)+R[i,(jj+1)%n]*sf
  y=x.copy();y[b:b+n*num]=R.reshape(-1,3).astype('<f4')
  B,old1,old2,E,T,N,child,d,edg=self.derive(k,y,f);pb=B@rad;pe=E@rad;gap=pe-pb
  if gap.min()<=1e-8:return None,{'heldNonmonotoneActualApertureToNewShaftTravel':True,'minimumTravelM':float(gap.min()),'requiredM':req}
  def clamp(v,lo,hi):p=v@rad;return v+(np.clip(p,lo,hi)-p)[:,None]*rad
  if shape=='cubic':
   p0=clamp(B+T*np.minimum(bridge*d,np.maximum(.22*d,.9*edg))+N*.006*d,pb,pb+.37*gap)
   p1=clamp(E-child*(.26*d),pb+.54*gap,pe-.035*gap)
   def curve(t):return (1-t)**3*B+3*(1-t)**2*t*p0+3*(1-t)*t*t*p1+t**3*E
   p1,p2=curve(1./3.),curve(2./3.)
  elif shape=='two-ring':
   p1=clamp(B+T*np.minimum(bridge*d,np.maximum(.12*d,.68*edg))+N*.01*d,pb+.025*gap,pb+.37*gap)
   p2=clamp(E-child*.26*d,pb+.55*gap,pe-.04*gap)
  elif shape.startswith('fair'):
   # Match the actual host tangent for the first ring, with only the
   # normal lift needed for real physical separation. The second ring
   # keeps the original true advancing branch tangent. Slight inward
   # radial travel on curved sides is allowed only if the strict actual
   # measured nonadjacent-contact gate passes (no tolerance waiver).
   lift=.010 if shape=='fair10' else .025 if shape=='fair25' else .050
   q0=B+T*np.minimum(bridge*d,np.maximum(.10*d,.80*edg))+N*lift*d
   p1=clamp(q0,pb-.06*gap,pb+.28*gap)
   p2=clamp(E-child*(.28*d),pb+.50*gap,pe-.025*gap)
  elif shape=='linear':p1=B+(E-B)/3.;p2=B+2.*(E-B)/3.
  else:raise ValueError(shape)
  y[g['first']]=p1.astype('<f4');y[g['second']]=p2.astype('<f4')
  return y,{'actualApertureRadialDepartureBlend':alpha,'actualMinimumHostSupportClearanceM':float((y[g['shaft']]@rad).min()-support),'actualRequiredDepartureTranslationM':float(req),'actualNewRingProcessionMinimumForwardM':float(dots.min()),'actualMinimumBridgeOutwardTravelM':float(gap.min()),'actualProtectedExactSourceRing':num,'actualPhysicalHostWindingRadians':wind,'actualUnclippedAngularNonPositiveSteps':int((steps<=0).sum()),'actualNewOriginalProximalCentersM':nc.tolist()}
