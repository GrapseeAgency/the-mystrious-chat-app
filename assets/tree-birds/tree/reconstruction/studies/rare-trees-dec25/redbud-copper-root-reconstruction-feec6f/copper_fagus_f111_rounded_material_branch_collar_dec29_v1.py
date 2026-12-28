"""Actual f111 Copper arm01: rounded cambial aperture instead of V2's
rectangular host patch, preserving its exact connected shaft shift, own
cross sections and original two-ring cubic bridge rules. A square-to-disk
material map turns original rectangular stations into natural rounded
opening, on exact original stem fan surface. No fabricated source axis,
no arbitrary magnitude sweep. Earlier V2 held orientation remains binding.
"""
import numpy as np
from copper_fagus_cold_f111_arm01_connected_child_seat_dec28_v2 import make as v2
from copper_fagus_cold_f111_arm01_measured_stem_material_aperture_dec28_v1 import unit
def make(raw,ids,bd,tr,shaft):
 x=np.asarray(raw,dtype='<f4');ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));y,old=v2(x,ids,bd,tr,shaft)
 # Same original stem and same physical branch seat/radius used by V2.
 grid=x[ix[np.arange(5952)]].reshape(93,64,3).astype(float);C=grid.mean(1);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
 rs=np.unique(bd//64);js=np.unique(bd%64);assert np.array_equal(rs,np.arange(39,43)) and np.array_equal(js,np.arange(39,47))
 s=x[ix[shaft]].astype(float);sc=s.mean(0);rad=float(np.mean(np.linalg.norm(s-sc,axis=1)));half=1.35*rad
 d=C[1:]-C[:-1];u=np.clip(np.sum((sc-C[:-1])*d,axis=1)/np.sum(d*d,axis=1),0.,1.);proj=C[:-1]+u[:,None]*d;idx=int(np.argmin(np.linalg.norm(sc-proj,axis=1)));seat=float(arc[idx]+u[idx]*(arc[idx+1]-arc[idx]));mid=float((js[0]+js[-1])*.5)
 hostgrid=(1-u[idx])*grid[idx]+u[idx]*grid[idx+1];angular=np.r_[0,np.cumsum(np.linalg.norm(np.diff(hostgrid[np.r_[js,js[-1]+1]],axis=0),axis=1))]
 jhalf=float((js[-1]-js[0])*.5*(2*half/angular[len(js)-1]))
 def sample(U,J):
  i=int(np.clip(np.searchsorted(arc,U,side='right')-1,0,len(arc)-2));t=float((U-arc[i])/(arc[i+1]-arc[i]));j=int(np.floor(J));v=float(J-j)
  A=grid[i,j%64];B=grid[i,(j+1)%64];D=grid[i+1,j%64];E=grid[i+1,(j+1)%64]
  return A*(1-v)+B*(v-t)+E*t if v>=t else A*(1-t)+E*v+D*(t-v)
 # Analytically continuous and injective square-to-disk on interior.
 # All original boundary material points map precisely to the ellipse,
 # preserving their order; original center/extent not arbitrary.
 host=[]
 for i in rs:
  a=2*float((arc[i]-arc[rs[0]])/(arc[rs[-1]]-arc[rs[0]]))-1
  for j in js:
   b=2*float((j-js[0])/(js[-1]-js[0]))-1
   aa=a*np.sqrt(1-b*b/2);bb=b*np.sqrt(1-a*a/2)
   k=int(i*64+j);y[ix[k]]=sample(seat+aa*half,mid+bb*jhalf).astype('<f4');host.append(k)
 # Recompute same actual transition ring controls to V2 unchanged shaft.
 p=y[ix[bd]].astype(float);s=y[ix[shaft]].astype(float);sn=y[ix[shaft+len(shaft)]].astype(float);axis=unit(sn.mean(0)-s.mean(0));ht=unit(d[idx]);hc=proj[idx]
 q=np.arange(len(p))*len(s)/len(p);ii=np.floor(q).astype(int);f=(q-ii)[:,None];end=s[ii]*(1-f)+s[(ii+1)%len(s)]*f
 delta=end-p;norm=p-hc;norm-=ht[None,:]*np.sum(norm*ht,axis=1)[:,None];norm=unit(norm);tangent=delta-norm*np.sum(delta*norm,axis=1)[:,None]
 c0=p+.37*tangent+.025*rad*norm;c1=end-axis[None,:]*(.31*np.linalg.norm(delta,axis=1)[:,None])
 for t,rr in zip((1/3,2/3),tr):y[ix[rr]]=(((1-t)**3*p+3*(1-t)**2*t*c0+3*(1-t)*t*t*c1+t**3*end)).astype('<f4')
 ref,_=v2(x,ids,bd,tr,shaft)
 outside=~np.isin(ids,np.r_[host,tr.ravel()]);assert np.array_equal(ref[outside],y[outside])
 return y,{'actualPriorV2RigidShaftAndAllOutsideRowsExact':int(outside.sum()),'actualOriginalSourceClockNotChanged':True,'actualHostMaterialIDs':host,'actualSourceApertureRadiusM':half,'actualSourceMaterialSeatM':seat,'actualRoundedMap':'order-preserving square to disk on original fan geometry','actualPriorV2Material':old}
