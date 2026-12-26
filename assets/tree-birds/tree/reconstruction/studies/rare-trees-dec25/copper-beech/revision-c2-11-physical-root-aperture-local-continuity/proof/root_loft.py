"""Actual proximal root support and monotone physical collar loft.
Existing stem host boundary and entire outer root remain immutable.
Use local root shaft translation into actual outside-host supporting plane,
with fade before first existing buried shared child boundary. No fake cuff.
"""
import numpy as np
from root_collar_fairing import RootCollarGeometry,unit,need
class RootLoftGeometry(RootCollarGeometry):
 def __init__(self,a,L,faces):
  super().__init__(a,L,faces)
  for k,g in self.roster.items():
   b,n,t=L[k];nring=len(t)
   protected=[(i-b)//n for key,s in L.sockets.items() if s['host']==k for i in s['boundary'] if b<=i<b+n*nring]
   first=min(protected,default=nring-1);move=min(first,10,nring-2);need(move>=2,'actual proximal root has enough exact shaft before existing shared child boundary')
   shaft=np.arange(b,b+n*move);g['localProximalShaftCount']=move;g['firstUnchangedSharedOrOuterRing']=move;g['actualFirstBuriedChildRing']=first;g['moved']=np.r_[g['moved'],shaft]
   local=sorted({f for i in g['moved'] for f in self.vf[int(i)]});g['localFaces']=local;g['rootface']=set(local)
   g['localEdges']=sorted({tuple(sorted((int(i),int(j)))) for f in local for i,j in zip(self.face[f],np.roll(self.face[f],-1))})
 def loft(self,k,x,f,clearance,mode,h,c,phase_weight):
  g=self.roster[k];b,n,t=self.L[k];num=g['localProximalShaftCount'];tube=x[b:b+n*len(t)].astype(float).reshape(-1,n,3);cent=tube.mean(1)
  brd=x[g['boundary']].astype(float);b0,ns,ts=self.L['stem'];stem=x[b0:b0+ns*len(ts)].astype(float).reshape(-1,ns,3);center=stem[0].mean(0)
  radial=brd.mean(0)-center;radial[2]=0;radial=unit(radial);rootdir=unit(cent[min(2,num)]-cent[0]);dot=float(rootdir@radial);need(dot>.22,'actual root outward path')
  radius=float(np.max(np.linalg.norm(tube[0]-cent[0],axis=1)))
  zlim=float(max(brd[:,2].max(),tube[0,:,2].max())+1.25*radius)
  host=stem[stem[:,:,2].min(1)<=zlim].reshape(-1,3)
  support=float((host@radial).max());minroot=float((tube[0]@radial).min())
  required=max(0.,support-minroot+clearance*radius)/dot
  arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))]
  available=float(arc[num]);need(available>1e-10,'actual root proximal material extent')
  # Strictly preserve the existing buried lateral boundary and root end.
  # With smooth displacement derivative capped, no reversed shaft rings.
  if required>.50*available:return None,{'heldInsufficientActualProximalMaterial':True,'requiredM':required,'availableM':available}
  t0=np.clip(arc[:num]/available,0,1);fade=(1-t0)**2*(1+2*t0)
  y=x.copy();moved=tube[:num].copy()+fade[:,None,None]*required*rootdir[None,None,:]
  # Angular mapping follows the actual host perimeter projection instead
  # of arbitrarily reusing the first rectangular patch corner.
  q=moved[0]-moved[0].mean(0);X=unit(q[0]-rootdir*float(q[0]@rootdir));Y=unit(np.cross(rootdir,X))
  br=brd-brd.mean(0);angle=np.arctan2(br@Y,br@X);expect=np.arange(len(br))*2*np.pi/len(br);phase=float(np.arctan2(np.sin(angle-expect).mean(),np.cos(angle-expect).mean()))
  phase=float(np.clip(phase,-np.pi/3,np.pi/3))*phase_weight
  for i in range(num):
   if phase==0.:break
   C=moved[i].mean(0);v=moved[i]-C;axis=unit(cent[min(i+1,len(cent)-1)]-cent[max(i-1,0)]);t1=phase*fade[i];moved[i]=C+v*np.cos(t1)+np.cross(axis,v)*np.sin(t1)+np.sum(v*axis,axis=1)[:,None]*axis*(1-np.cos(t1))
  y[b:b+n*num]=moved.reshape(-1,3).astype('<f4')
  B,old1,old2,end,T,N,child,dist,edge=self.derive(k,y,f)
  pb=B@radial;pe=end@radial;gap=pe-pb
  if np.min(gap)<=1e-9:return None,{'heldRootShaftNotBeyondHostWindow':True,'minProjectedTravelM':float(np.min(gap))}
  def clamp(v,lo,hi):
   s=v@radial;return v+(np.clip(s,lo,hi)-s)[:,None]*radial
  if mode=='cubic':
   p0=B+T*np.minimum(h*dist,np.maximum(.32*dist,1.15*edge))+N*.005*dist
   p0=clamp(p0,pb,pb+.36*gap)
   p1=clamp(end-child*c*dist,pb+.54*gap,pe-.035*gap)
   def cubic(t):return (1-t)**3*B+3*(1-t)**2*t*p0+3*(1-t)*t*t*p1+t**3*end
   A,B2=cubic(1./3),cubic(2./3)
  elif mode=='two-ring':
   A=clamp(B+T*np.minimum(h*dist,np.maximum(.12*dist,.68*edge))+N*.01*dist,pb+.025*gap,pb+.38*gap)
   B2=clamp(end-child*c*dist,pb+.55*gap,pe-.045*gap)
  else:raise ValueError(mode)
  y[g['first']]=A.astype('<f4');y[g['second']]=B2.astype('<f4')
  R={'actualRootOutwardSupportClearanceM':float((moved[0]@radial).min()-support),'actualOriginalRequiredProximalTranslationM':required,'actualProximalFadeArcM':available,'actualRootOriginalRadiusM':radius,'actualLocalHostProjectedMinimumTravelM':float(gap.min()),'actualPhysicalAngularAlignmentRadians':phase,'actualUnchangedOuterSourceRingIndex':num,'actualFirstBuriedChildSharedRingIndex':g['actualFirstBuriedChildRing']}
  return y,R
