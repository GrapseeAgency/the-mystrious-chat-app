"""Continuous per-point longitudinal/crosswise mature bark shading coordinates."""
import numpy as np
from cambial_wood import bases
ATTR='Bark local axial grain coordinates'
def bark_axis_coordinates(a,L,xyz):
 z=np.full((len(xyz),3),np.nan,float)
 witnesses=[]
 for k,x in a.items():
  b,n,t=L[k];ids=np.arange(b,b+n*len(t)).reshape(len(t),n)
  tube=np.asarray(xyz[ids],float);cent=tube.mean(axis=1)
  rel=tube-cent[:,None,:]
  arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(cent,axis=0),axis=1))]
  _,lat,up=bases(x['path'],t,L.refs[k])
  offset=np.zeros(3,float)
  host=x['host']
  if host is not None:
   if k in L.sockets:
    hids=np.asarray(L.sockets[k]['boundary'],int);offset=z[hids].mean(axis=0)
   else:
    hb,hn,ht=L[host];hi=int(np.argmin(np.abs(ht-x['seat'])))
    offset=z[hb+hi*hn:hb+(hi+1)*hn].mean(axis=0)
  coords=np.stack((np.sum(rel*lat[:,None,:],axis=2),np.sum(rel*up[:,None,:],axis=2),np.broadcast_to(arc[:,None],(len(t),n))),axis=2)+offset
  z[ids.ravel()]=coords.reshape(-1,3)
  if k in L.sockets:
   sock=L.sockets[k];bdy=np.asarray(sock['boundary'],int);m=len(bdy);v=z[bdy]
   u=np.arange(m,dtype=float)*n/m;ii=np.floor(u).astype(int);aa=u-ii
   leaf=coords[0,ii]*(1.-aa[:,None])+coords[0,(ii+1)%n]*aa[:,None]
   for w,ring in zip((1./3.,2./3.),sock['transitionRings']):
    z[np.asarray(ring,int)]=(1.-w)*v+w*leaf
   witnesses.append((k,float(np.max(np.linalg.norm(z[np.asarray(sock['transitionRings'][0],int)]-v,axis=1)))))
 if not np.isfinite(z).all():raise ValueError('local bark grain data does not cover all preserved vertices')
 return z.astype(np.float32),witnesses
