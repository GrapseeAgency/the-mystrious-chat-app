"""Source-only localized outer-bark age fields; exact topology untouched."""
import numpy as np
import cambial_wood as C
BARK_FRAME_LAST=282
FIELDS=('Bark maturation starts at','Bark maturation span','Bark root tissue weight')

def bark_age_fields(slug,a,L,meta):
 """Nominal axial station reach + restrained maturation lag/window.
 This is an artist-calibrated edit chronology, not a measured histological
 age or growth ring count. Early compressed tip stations remain young
 until their actual modeled mature-seat reach. Root tissue is not green.
 """
 bee=slug=='copper-beech'
 n=len(meta);start=np.full(n,np.nan,np.float32);span=np.full(n,np.nan,np.float32);root=np.full(n,np.nan,np.float32)
 for k,x in a.items():
  base,side,t=L[k];first=int(L.axis_birth[k]);dates=np.arange(max(1,first),BARK_FRAME_LAST+1,dtype=np.int32)
  if len(dates)==0:raise ValueError('unexpected future axis outside authored growth')
  reach=np.array([C.reach(x,int(f)) for f in dates],float)
  if not(np.all(np.isfinite(reach)) and np.min(np.diff(reach),initial=0.)>=-1e-10 and reach[-1]>=1.-1e-10):raise ValueError('non-monotonic or incomplete exact source reach')
  reach=np.maximum.accumulate(reach)
  ix=np.searchsorted(reach+1e-10,t,side='left');ix=np.minimum(ix,len(dates)-1)
  station=dates[ix];lag=(24. if bee else 28.) if x['level']<3 or x['root'] else 14.
  duration=(139. if bee else 158.) if x['level']<3 or x['root'] else (82. if bee else 94.)
  # These windows are authored scene-frame choices tied to local
  # emergence; the 672-frame edit is explicitly not calendar days.
  rr=np.repeat(station.astype(float)+lag,side)
  sl=slice(base,base+len(rr));start[sl]=rr;span[sl]=duration;root[sl]=float(bool(x['root']))
 # The exact shared host boundary and first branch-ring field values
 # blend across existing two saddle rings; no color cut or geometry edit.
 for k,sock in L.sockets.items():
  base,side,_=L[k];hostids=np.asarray(sock['boundary'],int);m=len(hostids)
  uu=np.arange(m,dtype=float)*side/m;ii=np.floor(uu).astype(int);aa=uu-ii
  for w,ring in zip((1./3.,2./3.),sock['transitionRings']):
   for vals in (start,span,root):
    child=vals[base+ii]*(1.-aa)+vals[base+(ii+1)%side]*aa
    vals[np.asarray(ring,int)]=(1.-w)*vals[hostids]+w*child
 if not(np.isfinite(start).all() and np.isfinite(span).all() and np.isfinite(root).all() and float(start.min())>=1. and float(span.min())>0. and float(root.min())>=0. and float(root.max())<=1.):raise ValueError('incomplete local bark attribute roster')
 return start,span,root

def maturity_weight(frame,start,span):
 """Exact source math of the material clock; freezes before seasonal edit."""
 f=max(1.,min(282.,float(frame)));u=np.clip((f-start)/span,0.,1.)
 return u*u*(3.-2.*u)
