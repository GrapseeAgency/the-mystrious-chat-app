"""Round real buried root body by transporting the exact original native ring.
Rejected R4 cropped root shows a lifted tip on an already flattened/steep
section. This restores the actual older unflattened native cross-section,
with coherent tangent frame along the same rooted current path, and places
the real rounded body just below the grade. No new root, face or reindex.
"""
import numpy as np
from grounded_root_relief import grade,smooth,need
from r5_root_section_support import PROFILES,physical_frame
def unit(x):return x/max(np.linalg.norm(x),1e-12)
def frame(cent,side):
 d=np.gradient(cent,axis=0);d=np.array([unit(x) for x in d]);U=[];V=[];prev=None
 for i,t in enumerate(d):
  a=side[i] if prev is None else prev
  u=unit(a-t*np.dot(a,t))
  if np.linalg.norm(u)<.9:u=unit(side[i]-t*np.dot(side[i],t))
  if np.dot(u,side[i])<0:u=-u
  v=unit(np.cross(t,u));U.append(u);V.append(v);prev=u
 return d,np.array(U),np.array(V)
def actual_ring_local(original):
 c,station,D,S,L,H=physical_frame(original);d,U,V=frame(c,np.column_stack((S,np.zeros(len(S)))))
 x=original-c[:,None,:]
 # The actual old original per-vertex native circle/eccentricity is kept.
 return np.einsum("ijk,ik->ij",x,U),np.einsum("ijk,ik->ij",x,V),np.einsum("ijk,ik->ij",x,d),c
def restore_ring(q,original,profile,weight,first=.0,blend1=.70,body=.94,restore_until=8):
 C,st,D,S,L,H=physical_frame(q);OC,ost,od,os,OL,OH=physical_frame(original)
 u,v,a,re=actual_ring_local(original)
 n,m=L.shape;need((n,m)==(13,14) and np.min(np.diff(st))>1e-8,"same actual original root body and station order")
 top=H.max(1);W=np.ptp(L,axis=1);OW=np.ptp(OL,axis=1);h0=float(top[0]);need(h0>1e-6 and np.min(OW)>1e-6,"actual prior original round root and current shoulder")
 e=len(profile);T=top.copy()
 for j,t in enumerate(profile):T[j]=min(top[j],h0*t)
 # The same actual genuine body taper is transported. Use the measured
 # current full width as a bounded envelope, not an enlarged new root.
 scale=np.minimum(1.,np.maximum(.66,W/np.maximum(OW,1e-12)*1.04))*body
 # Determine an actual buried centerline for the original round section.
 # Keep actual XY path, original root rest of world and deepest end.
 cent=C.copy();rvert=np.max(np.abs(v),axis=1)*scale
 for j in range(1,restore_until+1):
  cent[j,2]=grade(C[j,0],C[j,1])+T[j]-rvert[j]*.90
 side=np.column_stack((S,np.zeros(n)))
 # Smooth bounded updates of centerline elevation with the actual source
 # perpendicular frame. We never chase a steep isolated top vertex.
 for _ in range(9):
  d,U,V=frame(cent,side)
  x=cent[:,None,:]+scale[:,None,None]*(u[:,:,None]*U[:,None,:]+v[:,:,None]*V[:,None,:]+a[:,:,None]*d[:,None,:])
  h=x[:,:,2]-grade(x[:,:,0],x[:,:,1]);err=T-h.max(1)
  for j in range(1,restore_until+1):cent[j,2]+=.43*np.clip(err[j],-.04,.04)
  z=cent[:,2].copy()
  for j in range(2,restore_until):cent[j,2]=.83*z[j]+.085*(z[j-1]+z[j+1])
 d,U,V=frame(cent,side);x=cent[:,None,:]+scale[:,None,None]*(u[:,:,None]*U[:,None,:]+v[:,:,None]*V[:,None,:]+a[:,:,None]*d[:,None,:])
 out=q.copy()
 for j in range(restore_until+1):
  f=first if j==0 else blend1 if j==1 else 1.
  if j==restore_until-1:f*=.45
  if j==restore_until:f*=.12
  out[j]=q[j]+weight*f*(x[j]-q[j])
 out[restore_until+1:]=q[restore_until+1:]
 return out
def reshape(current,original,roots,meta,age,species,first=.0,blend1=.55,body=.83,restore_until=8,start=.68,end=.94):
 need(current.shape==original.shape and current.dtype==original.dtype==np.float32,"actual original native body and current R4 source key")
 weight=float(smooth(start,end,age));out=current.copy()
 if weight<=0:return out,[]
 for r in roots:
  i=r["axis"];ids=np.asarray(r["rings"],np.int32);cols=np.asarray(r["collars"],np.int32);q=current[ids].astype(np.float64);o=original[ids].astype(np.float64)
  _,_,_,_,l,h=physical_frame(q)
  if h[0].max()<=1e-6 or np.min(np.ptp(l,axis=1))<=1e-6:continue
  z=restore_ring(q,o,PROFILES[species][i],weight,first,blend1,body,restore_until);out[ids]=z.astype(np.float32)
  corr=z[0]-q[0];phase=np.asarray(r["collar_to_first_ring"],np.int32)
  out[cols[0]]=(current[cols[0]].astype(np.float64)+.20*corr[phase]).astype(np.float32)
  out[cols[1]]=(current[cols[1]].astype(np.float64)+.58*corr[phase]).astype(np.float32)
  need(np.array_equal(out[ids[-2:]],current[ids[-2:]]),"actual unchanged old deepest root end")
  zn=out[ids].astype(np.float64);hh=zn[:,:,2]-grade(zn[:,:,0],zn[:,:,1]);need(not np.any((hh.max(1)[1:]>.004)&(hh.min(1)[1:]>0.)),"no visible suspended root section")
 return out,[]
