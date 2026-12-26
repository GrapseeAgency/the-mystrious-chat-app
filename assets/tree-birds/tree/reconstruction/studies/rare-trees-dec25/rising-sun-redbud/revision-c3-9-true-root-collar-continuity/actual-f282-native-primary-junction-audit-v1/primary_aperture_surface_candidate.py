"""Physical original parent-aperture surface-guided collar candidate.

The old two transition rings flatten/flip across the broad cylindrical
stem aperture. Instead interpolate each boundary vertex along its actual
original deleted stem patch's bilinear material coordinates towards the
physical central parent surface, while gradually adding the real new
child first ring displacement and measured tangent. This retains all old
shared face indices and separate actual branch donor geometry.
"""
import numpy as np
from primary_aerial_candidate_v2 import Candidate as Previous
class ApertureCandidate(Previous):
 def solve(self,k,x,f,prior,power=2.15,contract=1.,tangent=.08):
  # The tested predecessor's exact real proximal shaft, actual angular
  # correspondence and protected outer/shared ring are retained.
  y,info=self.loft(k,x,f,*prior)
  if y is None:return None,info
  g=self.roster[k];b0,ns,ts=self.L['stem'];stem=x[b0:b0+ns*len(ts)].astype(float).reshape(-1,ns,3);B=g['boundary']
  s=self.L.sockets[k];uv=np.stack(((B-b0)//ns,((B-b0)%ns-((B[0]-b0)%ns))%ns),1).astype(float)
  mn=uv.min(0);mx=uv.max(0);assert mx[0]-mn[0]==s['axialCells'] and mx[1]-mn[1]==s['angularCells']
  center=(mn+mx)*.5;j0=int((B[0]-b0)%ns)
  def patch(q):
   u=q[:,0];v=q[:,1];i=np.floor(u).astype(int);j=np.floor(v).astype(int);i=np.minimum(i,len(stem)-2);s=(u-i)[:,None];t=(v-j)[:,None];j=(j+j0)%ns;j1=(j+1)%ns
   return (1-s)*((1-t)*stem[i,j]+t*stem[i,j1])+s*((1-t)*stem[i+1,j]+t*stem[i+1,j1])
  assert np.max(np.abs(patch(uv)-x[B].astype(float)))<1e-12
  Q=patch(center[None,:])[0];B0,Aold,Bold,E,T,N,child,d,edg=self.derive(k,y,f)
  _,_,_,_,rad,_,_,_,_,_=self.physical(k,x,f)
  delta=E-Q
  def bridge(s):
   # Starting derivative follows actual host patch, not an invented
   # radial cylinder blend. End is the exact newly measured shaft.
   h=patch(center[None,:]+(uv-center[None,:])*(1.-s)**contract)
   ans=h+delta*s**power-child*(d*tangent*s*s*(1.-s))
   return ans
  y[g['first']]=bridge(1/3).astype('<f4');y[g['second']]=bridge(2/3).astype('<f4')
  return y,{**info,'actualOriginalDeletedParentSurfaceMaterialCoordinatesExact':True,'actualParentApertureCenterWorldM':Q.tolist(),'actualSurfaceBlendPower':power,'actualApertureContractPower':contract,'actualTerminalTangentFactor':tangent,'actualNewIntermediateRootProjectedTravelM':[float(np.min((y[g['first']].astype(float)-B0)@rad)),float(np.min((E-y[g['second']].astype(float))@rad))]}
