"""Limit transverse twist in flexible 5 × 5 petal nets. Preserve both
centred derivatives in the unconstrained local step and hold the original
cast banners fixed in the full and ageing poses for the inherited handoff."""
def relax(stages,locked,steps=31):
 t=np.unique(np.r_[np.linspace(0.,1.,13),np.linspace(.6,.785,10)])
 weights=np.c_[(1-t)*(1-2*t),4*t*(1-t),t*(2*t-1),0*t]
 W=np.concatenate([weights,[[0,0,.67,.33],[0,0,.33,.67],[0,0,0,1]]]).astype('f')
 scaled=W/np.sum(W*W,axis=1,keepdims=True)
 p=stages[:,:,27:152,:].reshape(-1,4,5,5,5,3).transpose(0,2,1,3,4,5).astype('f').copy()
 fixed=p[locked,0,2:].copy()
 q=p.reshape(-1,4,75)
 for it in range(steps):
  xyz=(W@q).reshape(-1,len(W),5,5,3)
  p0=xyz[:,:,:4,:4];p1=xyz[:,:,:4,1:];p2=xyz[:,:,1:,1:];p3=xyz[:,:,1:,:4]
  dx=p1-p0;dy=p3-p0;eta=(p2-p3)-dx
  def norm2(x):return np.einsum('...i,...i->...',x,x)
  a=np.cross(dx+eta*.5,dy+eta*.5)
  b=np.maximum(norm2(np.cross(p2-p0,eta)),norm2(np.cross(p1-p3,eta)))
  factor=1.5*np.sqrt(norm2(a)/np.maximum(1.e-24,b))
  where=np.where(factor<.9999)
  if where[0].size==0:break
  pidx,time,row,col=where
  weight=1.-factor[where]
  offs=(.281*weight[:,None]*eta[where])[:,None,:]*scaled[time,:,None]
  loc=pidx*16+row*4+col
  offs/=np.bincount(loc)[loc,None,None]
  flat=q.reshape(-1,4,5,5,3)
  for ri,ci,sign in [(0,0,-1),(1,1,-1),(1,0,1),(0,1,1)]:
   np.add.at(flat,(pidx,slice(None),row+ri,col+ci,slice(None)),offs*sign)
  p[locked,0,2:]=fixed
  seam=.5*(p[:,3,2:,:,0]+p[:,4,2:,:,0])
  p[:,3,2:,:,0]=seam;p[:,4,2:,:,0]=seam
  if it==3 or it==8 or it==steps-1:
   log('high-twist control cells',it+1,len(row),round(float(factor.min()),3))
 stages[:,:,27:152,:]=p.transpose(0,2,1,3,4,5).reshape(-1,4,125,3)
 return stages
