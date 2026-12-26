"""Actual first primary branch shoot departure, source-only candidate.
Before any owning child/organ emerges, the very compressed original ring
deck backtracks across itself. Keep every original native cross-section
and true analytic shoot arc at the same existing source reach; advance
from the real original host surface instead of a backwards cylinder.
"""
import numpy as np
from cambial_wood import mapped,sample,tangents,reach
from root_collar_fairing import unit,normal
from primary_aerial_candidate_v2 import rot
from primary_aperture_surface_candidate import ApertureCandidate
class TinyDeparture(ApertureCandidate):
 def entire_branch_local_scope(self,k,f):
  g=self.roster[k];b,n,t=self.L[k];m=np.r_[g['first'],g['second'],np.arange(b,b+n*len(t))]
  active=self.active(f);local=sorted({fi for v in m for fi in self.vf[int(v)] if active[fi]})
  # V1 included dormant future-child faces in surface-normal metrics;
  # their edges have no active incident faces. The exact active source
  # topology must still be manifold; explicitly assert every active
  # edge's two faces, not waive a real source failure.
  ed=sorted({tuple(sorted((int(i),int(j)))) for fi in local for i,j in zip(self.face[fi],np.roll(self.face[fi],-1))})
  assert all(len([fi for fi in self.edge[e] if active[fi]])==2 for e in ed)
  q=dict(g);q.update(moved=m,localFaces=local,rootface=set(local),localEdges=ed)
  return q
 def tiny(self,k,x,f,departure=.8,margin=.03,warp=.7,power=2.4,contract=1.):
  g=self.roster[k];b,n,t=self.L[k];tube,cent,B,axis,rad,branch,norm,H0,arc,num=self.physical(k,x,f);rr=max(reach(self.a[k],f),.00018)
  if rr>.16:return None,{'heldNotTinyShootSourceReach':rr}
  # Every actual future shared child remains dormant at this source age.
  children=[q for q,xx in self.a.items() if xx['host']==k]
  if any(f>=self.L.axis_birth[q] for q in children):return None,{'heldActualLivingChildAlreadyUsesWholeBranch':True}
  # Actual source path samples of the same one growing shoot. The former
  # pushed first ring was above/behind its compressed later tip rings.
  path=self.a[k]['path'];tv=mapped(t,rr);orig=sample(path,tv);P=orig-orig[0];T=tangents(path,tv);direction=unit(rad*departure+T[0]*(1.-departure))
  curve=rot(P,T[0],direction);newT=rot(T,T[0],direction);newT=unit(newT)
  # Exact original native root collar host patch parameter and center.
  b0,ns,ts=self.L['stem'];stem=x[b0:b0+ns*len(ts)].astype(float).reshape(-1,ns,3);Bids=g['boundary'];s=self.L.sockets[k];uv=np.stack(((Bids-b0)//ns,((Bids-b0)%ns-((Bids[0]-b0)%ns))%ns),1).astype(float);mn=uv.min(0);mx=uv.max(0);assert mx[0]-mn[0]==s['axialCells'] and mx[1]-mn[1]==s['angularCells'];center=(mn+mx)*.5;j0=int((Bids[0]-b0)%ns)
  def patch(q):
   u=q[:,0];v=q[:,1];i=np.minimum(np.floor(u).astype(int),len(stem)-2);j=np.floor(v).astype(int);s=(u-i)[:,None];t0=(v-j)[:,None];j=(j+j0)%ns;j1=(j+1)%ns
   return (1-s)*((1-t0)*stem[i,j]+t0*stem[i,j1])+s*((1-t0)*stem[i+1,j]+t0*stem[i+1,j1])
  Q=patch(center[None,:])[0];assert np.max(np.abs(patch(uv)-B))<1e-12
  native_offsets=[]
  for i in range(len(t)):
   nn=normal(tube[i]);nn=nn if nn@T[i]>0 else -nn
   native_offsets.append(rot(tube[i]-cent[i],nn,newT[i]))
  R=np.asarray(native_offsets,float);radius=float(np.linalg.norm(R[0],axis=1).max());sup=float((H0@rad).max());start=Q+rad*(max(0.,sup-Q@rad-float((R[0]@rad).min()))+margin*radius)
  # Same angular material mapping on every very short ring to avoid a
  # twisting corkscrew at the extremely compressed source tip.
  X=unit(R[0,0]);X=unit(X-direction*(X@direction));Y=unit(np.cross(direction,X));v=B-B.mean(0);ang=np.arctan2(v@Y,v@X);steps=np.arctan2(np.sin(np.roll(ang,-1)-ang),np.cos(np.roll(ang,-1)-ang));w=float(steps.sum())
  if abs(w-2*np.pi)>1e-5:return None,{'heldTinyApertureWinding':w}
  fit=np.maximum(steps,.002);fit*=2*np.pi/fit.sum();fit=np.r_[0.,np.cumsum(fit)]+ang[0];u=np.arange(n)*len(B)/n;i=u.astype(int);s=u-i;target=fit[i]*(1-s)+fit[i+1]*s;old=np.arange(n)*2*np.pi/n;theta=old+(target-old)*warp;uv0=np.mod(theta/(2*np.pi)*n,n);j=uv0.astype(int);q=(uv0-j)[None,:,None];R=R[:,j]*(1-q)+R[:,(j+1)%n]*q
  V=start[None,None,:]+curve[:,None,:]+R;y=x.copy();y[b:b+n*len(t)]=V.reshape(-1,3).astype('<f4')
  # Fill the exact original deleted native stem aperture with the real
  # root-of-shoot geometry. No rest patch face painted or hidden.
  m=len(B);uu=np.arange(m)*n/m;j=uu.astype(int);v0=(uu-j)[:,None];E=V[0,j]*(1-v0)+V[0,(j+1)%n]*v0
  delta=E-Q
  def bridge(s):return patch(center[None,:]+(uv-center[None,:])*(1.-s)**contract)+delta*s**power
  y[g['first']]=bridge(1/3).astype('<f4');y[g['second']]=bridge(2/3).astype('<f4')
  return y,{'actualSourceTinyShootReach':rr,'actualOriginalAnalyticShootArcM':float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()),'actualSameRotatedShootArcM':float(np.linalg.norm(np.diff(curve,axis=0),axis=1).sum()),'actualNewFirstPhysicalRadiusM':radius,'actualAllOriginalDormantDirectChildren':children,'actualOriginalNativeTubeRingCount':len(t),'actualWholeTinyBranchSameOriginalRingTopology':True,'actualRealApertureSurfaceStartM':Q.tolist(),'actualPhysicalTinyShootDepartureStartM':start.tolist(),'actualOldNativeTubeFirstCenterM':cent[0].tolist(),'actualOldNativeTubeLastCenterM':cent[-1].tolist(),'actualNewBranchLastCenterM':(start+curve[-1]).tolist()}
