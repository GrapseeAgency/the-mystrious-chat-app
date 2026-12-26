"""Actual source primary root 03 visible crest broadening pilot.
The root already has a physical owner and genuine buried tip. Reshape the
same proximal root into a low irregular radial buttress near its measured
stem aperture, retain actual outer shared child boundary and exact terrain.
No Blender or original source mutation."""
import numpy as np
from root_collar_fairing import unit
from root_mapped_loft import RootMappedLoft
class RootCrestCandidate(RootMappedLoft):
 def solve(self,k,x,f,grade,amp,flatten,asym=.07):
  g=self.roster[k];b,n,t=self.L[k];num=g['localProximalShaftCount'];tube=x[b:b+n*len(t)].reshape(-1,n,3).astype(float);cent=tube.mean(1);B=x[g['boundary']].astype(float);stem_base=self.L['stem'][0];stem_sides=self.L['stem'][1];stem=x[stem_base:stem_base+stem_sides].astype(float).mean(0);rad=B.mean(0)-stem;rad[2]=0;rad=unit(rad);side=np.array((-rad[1],rad[0],0.))
  # Same root's true existing local tissue directions and actual stem
  # aperture bound the widening. No arbitrary root diameter or raised soil.
  old_half=float(np.max(np.abs((tube[0]-cent[0])@side)));host_half=float(np.ptp(B@side)*.5)
  peak_ratio=min(1.+amp,max(1.,host_half/max(old_half,1e-8)*.98))
  if peak_ratio<=1.+1e-9:return x.copy(),{'actualOriginalRootAlreadyFitsNarrowYoungHostAperture':True,'actualOriginalHostHalfWidthM':host_half,'actualOriginalPhysicalRootHalfM':old_half,'actualNoCrestAlterationBeforePhysicalApertureAllowsIt':True}
  # No sudden flattening when the actual trunk aperture first becomes
  # broader than the growing root. Vertical reshaping continuously follows
  # the exact measured widening, not a date switch.
  flatten=float(flatten*min(1.,(peak_ratio-1.)/max(amp,1e-15)))
  arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))];u=arc[:num]/arc[num];fade=(1-u)**2*(1+2*u);R=tube[:num].copy()
  for i in range(num):
   d=cent[min(i+1,len(cent)-1)]-cent[max(0,i-1)];d[2]=0;d=unit(d);lat=np.array((-d[1],d[0],0.));w=(tube[i]-cent[i])@lat;ori=tube[i]
   ori_ground=grade(ori[:,0],ori[:,1]);h=ori[:,2]-ori_ground;local=1.+(peak_ratio-1.)*fade[i];q=ori+lat[None,:]*(w*(local-1.)*(1.+asym*np.sign(w)*fade[i]))[:,None]
   newground=grade(q[:,0],q[:,1]);newrel=np.where(h>0,h*(1.-flatten*fade[i]),h);q[:,2]=newground+newrel;R[i]=q
  y=x.copy();y[b:b+n*num]=R.reshape(-1,3).astype('<f4')
  # Previous true source root collars stay, only smoothly redistribute the
  # exact difference between original and new physical first shaft ring.
  m=len(B);u=np.arange(m)*n/m;j=u.astype(int);s=(u-j)[:,None]
  old=(1-s)*tube[0,j]+s*tube[0,(j+1)%n];new=(1-s)*R[0,j]+s*R[0,(j+1)%n];delta=new-old
  y[g['first']]=(x[g['first']].astype(float)+delta*(1./3.)**1.45).astype('<f4')
  y[g['second']]=(x[g['second']].astype(float)+delta*(2./3.)**1.1).astype('<f4')
  def measure(P):
   r=[];above=[]
   for j in range(num):
    d=cent[min(j+1,len(cent)-1)]-cent[max(0,j-1)];d[2]=0;d=unit(d);lat=np.array((-d[1],d[0],0.));q=P[j];h=q[:,2]-grade(q[:,0],q[:,1]);sel=h>0
    r.append(float(np.ptp(q@lat)));above.append(float(np.ptp(q[sel]@lat)) if sel.any() else 0.)
   return r,above
  oldw,oldexp=measure(tube);neww,newexp=measure(R)
  return y,{'actualOriginalStemApertureLateralHalfM':host_half,'actualOriginalFirstPhysicalShaftHalfM':old_half,'actualMatureRootLateralRatioAtFirstRing':peak_ratio,'actualNewRootFlatGradeScaleAtBase':1.-flatten,'actualOriginalFullRootLateralWidthsM':oldw,'actualCandidateFullRootLateralWidthsM':neww,'actualOriginalExposedRootVertexLateralWidthsM':oldexp,'actualCandidateExposedRootVertexLateralWidthsM':newexp,'actualProtectedOriginalBuriedChildRing':num,'actualOuterRingAndAllChildVerticesAreByteExact':True}
