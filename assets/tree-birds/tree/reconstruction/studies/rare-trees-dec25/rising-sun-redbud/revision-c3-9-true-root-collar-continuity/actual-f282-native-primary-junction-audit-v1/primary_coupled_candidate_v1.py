"""Actual local primary scaffold continuity with tiny dormant child seats.
All physical shape sources immutable; no native. The same original indexed
stem and branches retain their owners, root/branch clocks and protected
outer geometry. Tiny active branch rings move with their dormant physical
descendant pivots; existing living child shared rings exact once relevant.
"""
import numpy as np
from cambial_wood import mapped,reach
from root_collar_fairing import unit
from primary_tiny_emergence_candidate_v2 import TinyDeparture
def smooth(v):q=np.clip(v,0,1);return float(q*q*(3-2*q))
class PrimaryCoupledCandidate:
 def __init__(self,a,L,faces,meta,mature,policy):
  self.a=a;self.L=L;self.meta=meta;self.G=TinyDeparture(a,L,faces,sorted(policy['matureBasePrimaryPolicy']));self.keys=tuple(self.G.roster);self.policy=policy;self.oldMatureR={k:self.radius(k,mature) for k in self.keys};self.owner={k:[] for k in a}
  for i,q in enumerate(meta):self.owner[q[0]].append(i)
  self.owner={k:np.asarray(v,int) for k,v in self.owner.items()};self.sub={}
  for k in a:
   self.sub[k]=[k]
  for k in reversed(tuple(a)):
   p=a[k]['host']
   if p is not None:self.sub[p].extend(self.sub[k])
 def radius(self,k,x):
  b,n,t=self.L[k];v=x[b:b+n].astype(float);return float(np.max(np.linalg.norm(v-v.mean(0),axis=1)))
 def ring(self,x,k,u,f):
  b,n,t=self.L[k];r=max(reach(self.a[k],f),.00018);v=mapped(t,r);u=min(float(u),reach(self.a[k],f));i=int(np.clip(np.searchsorted(v,u,side='right')-1,0,len(v)-2));q=float(np.clip((u-v[i])/max(v[i+1]-v[i],1e-15),0,1))
  A=x[b+i*n:b+(i+1)*n].astype(float);B=x[b+(i+1)*n:b+(i+2)*n].astype(float);ring=(1-q)*A+q*B
  center=ring.mean(0);rad0=ring[0]-center;rad1=ring[n//4]-center;axis=unit(np.cross(rad0,rad1));u0=unit(rad0-axis*(rad0@axis));v0=unit(np.cross(axis,u0));return center,np.stack((u0,v0,axis),axis=1),ring
 def dormant_follow(self,k,x,y,f):
  details=[];ids0=[]
  for child in (q for q in self.a if self.a[q]['host']==k):
   descendants=self.sub[child];assert all(self.L.axis_birth[q]>f for q in descendants),'tiny whole-branch correction must not move an already visible descendant'
   u=float(self.a[child]['seat']);old,A,_=self.ring(x,k,u,f);new,B,_=self.ring(y,k,u,f);R=B@A.T;assert np.max(np.abs(R@R.T-np.eye(3)))<1e-8 and abs(np.linalg.det(R)-1)<1e-8
   ids=np.concatenate([self.owner[q] for q in descendants]);assert len(ids)>0 and all(self.meta[i][0] in descendants for i in ids)
   y[ids]=((x[ids].astype(float)-old)@R.T+new).astype('<f4')
   ids0.extend(ids.tolist());details.append({'actualOriginalDirectDormantChild':child,'actualWholeDormantDescendantAxes':len(descendants),'actualWholeDormantSourceVertices':len(ids),'actualMaterialHostSeatParameter':u,'actualParentPhysicalSourceRingCenterShiftM':float(np.linalg.norm(new-old)),'actualDescendantRigidPoseRotationDeterminant':float(np.linalg.det(R))})
  return np.asarray(ids0,int),details
 def shape_policy(self,k,r):
  w=smooth(r);return {'arm/00':(3.,1.35,0.),'arm/01':(1.9+.5*w,1.35,.10*(1-w)),'arm/02':(2.4,.7,0.),'arm/03':(3.-1.1*w,.7+.3*np.sin(np.pi*r),.10*w)}[k]
 def apply(self,x,f):
  y=x.copy();all_ids=[];rows=[];tiny_rosters={}
  for k in self.keys:
   if f<self.L.axis_birth[k]:continue
   r=self.radius(k,x)/self.oldMatureR[k];t=self.policy['tinySourcePolicy'].get(str(f)+'/'+k)
   if t:
    tiny_rosters[k]=self.G.roster[k];self.G.roster[k]=self.G.entire_branch_local_scope(k,f);p,detail=self.G.tiny(k,x,f,*t)
    method='source tiny native existing shoot';params=t
   else:
    z=self.policy['matureBasePrimaryPolicy'][k];params=self.shape_policy(k,r);p,detail=self.G.solve(k,x,f,z,*params);method='actual existing host aperture surface'
    if k=='arm/00' and p is not None:
     # The real linear alternate and aperture-following candidate share
     # the exact same physical shaft. A constant 85% aperture blend keeps
     # proven contact clearance through expanding primary collar ages.
     lin,ld=self.G.loft(k,x,f,*z);assert lin is not None;ids=np.r_[self.G.roster[k]['first'],self.G.roster[k]['second']];w=self.policy['arm00ApertureSurfaceWeight']
     p[ids]=((1-w)*lin[ids].astype(float)+w*p[ids].astype(float)).astype('<f4')
   assert p is not None,(f,k,detail)
   ii=self.G.roster[k]['moved'];all_ids.extend(ii.tolist());y[ii]=p[ii]
   if t:
    jj,follow=self.dormant_follow(k,x,y,f);all_ids.extend(jj.tolist());detail['actualAllDormantDescendantsFollowMeasuredPhysicalHostRing']=follow
   rows.append({'axis':k,'actualSourceMatureRadiusFraction':r,'actualSourceReach':reach(self.a[k],f),'method':method,'parameters':params,'details':detail})
  assert len(all_ids)==len(set(all_ids)),('overlapping existing physical source edits',f)
  outside=np.ones(len(x),bool);outside[np.asarray(all_ids,int)]=False;assert np.array_equal(x[outside],y[outside]);return y,rows,np.asarray(all_ids,int),tiny_rosters
 def reset(self,rosters):
  for k,g in rosters.items():self.G.roster[k]=g
