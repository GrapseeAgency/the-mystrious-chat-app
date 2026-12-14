"""Relax local twist without touching the original donor shape. The four
arrays are bud, half turn, fully open and aged, not shape-key deltas."""
def relax(stages,locked,steps=94):
 import numpy as np
 t=np.unique(np.r_[np.linspace(0.,1.,25),np.linspace(.47,.786,21)])
 k=np.linspace(0.,1.,8)[1:]
 wd=np.c_[(1-t)*(1-2*t),4*t*(1-t),t*(2*t-1),0*t]
 W=np.vstack([wd,np.c_[0*k,0*k,1-k,k]]).astype('f')
 scaled=W/np.sum(W*W,axis=1,keepdims=True)
 p=stages[:,:,27:152,:].reshape(-1,4,5,5,5,3).transpose(0,2,1,3,4,5).astype('f').copy()
 fixed=p[locked,0,2:].copy()
 q=p.reshape(-1,4,25,3)
 def norm2(x):return np.einsum('...i,...i->...',x,x)
 def twist(p0,p1,p2,p3):
  dx=p1-p0;dy=p3-p0;eta=(p2-p3)-dx
  a=np.cross(dx+eta*.5,dy+eta*.5)
  b=np.maximum(norm2(np.cross(p2-p0,eta)),norm2(np.cross(p1-p3,eta)))
  return 1.48*np.sqrt(norm2(a)/np.maximum(1.e-24,b)),eta
 def gather():
  ids=[]
  for start in range(0,len(q),96):
   xyz=(W@q[start:start+96].reshape(-1,4,75)).reshape(-1,len(W),5,5,3)
   f,e=twist(xyz[:,:,:4,:4],xyz[:,:,:4,1:],xyz[:,:,1:,1:],xyz[:,:,1:,:4])
   o,d,y,x=np.where(f<.9985)
   ids.append(np.array([o+start,d,5*y+x]))
  return np.concatenate(ids,axis=1)
 def get(ids,cell):
  t,frame,i=ids
  return np.einsum('ik,ikj->ij',W[frame],q[t,:,i+cell])
 for it in range(steps):
  if it in (0,5,12,25,42,60,80,92):
   ids=gather()
   if not ids.shape[1]:break
   log('unsettled cell samples',it,ids.shape[1])
  f,e=twist(get(ids,0),get(ids,1),get(ids,6),get(ids,5))
  bad=f<1.
  if not bad.any():ids=ids[:,:0];continue
  idx,time,row=ids[:,bad]
  offs=(.276*(1.-f[bad])[:,None]*e[bad])[:,None,:]*scaled[time,:,None]
  loc=idx*25+row;offs/=np.bincount(loc)[loc,None,None]
  for jump,sign in [(0,-1),(6,-1),(1,1),(5,1)]:
   np.add.at(q,(idx,slice(None),row+jump),offs*sign)
  p[locked,0,2:]=fixed
  seam=.5*(p[:,3,:,:,0]+p[:,4,:,:,0])
  p[:,3,:,:,0]=seam;p[:,4,:,:,0]=seam
  # Skip temporarily quiet cells. Re-discover any active neighbours.
  ids=ids[:,f<.99998]
 stages[:,:,27:152,:]=p.transpose(0,2,1,3,4,5).reshape(-1,4,125,3)
 return stages
